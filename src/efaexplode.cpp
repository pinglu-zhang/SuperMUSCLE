#include "muscle.h"
#include "ensemble.h"
#include <set>
#include <sys/stat.h>

void cmd_efa_explode()
	{
	const string &InputFileName = opt(efa_explode);

	string Prefix;
	if (optset_prefix)
		Prefix = opt(prefix);

	string Suffix;
	if (optset_suffix)
		Suffix = opt(suffix);

	Ensemble E;
	E.FromFile(InputFileName);

	const uint MSACount = E.GetMSACount();
	set<string> Seen;
	vector<string> Outputs;
	for (uint i = 0; i < MSACount; ++i)
		{
		string Name = E.GetMSAName(i);
		if (Name.empty())
			Ps(Name, "%u", i);
		if (Name == "." || Name.find("..") != string::npos ||
		  Name.find_first_of("/\\:") != string::npos || Name.find('\0') != string::npos)
			Die("Unsafe EFA replicate name '%s'", Name.c_str());
		string Path = Prefix + Name + Suffix;
		if (!Seen.insert(Path).second)
			Die("Duplicate EFA output path '%s'", Path.c_str());
		struct stat Info;
		if (stat(Path.c_str(), &Info) == 0)
			Die("Refusing to overwrite existing EFA output '%s'", Path.c_str());
		Outputs.push_back(Path);
		}

	for (uint i = 0; i < MSACount; ++i)
		{
		const string &Path = Outputs[i];
		// Exclusive creation also rejects dangling links and concurrent writers.
		FILE *f = fopen(Path.c_str(), "wbx");
		if (!f)
			Die("Cannot create new EFA output '%s'", Path.c_str());
		E.GetMSA(i).ToFASTAFile(f);
		bool Bad = fflush(f) != 0 || ferror(f);
		if (fclose(f) != 0 || Bad)
			Die("Cannot write EFA output '%s'", Path.c_str());
		}
	}
