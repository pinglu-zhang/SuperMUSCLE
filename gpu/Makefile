# Unified Linux build for SuperMUSCLE (default CPU path + opt-in CUDA backend, or CPU_ONLY=1).
GPU_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
ROOT_DIR := $(abspath $(GPU_DIR)/..)
SRC_DIR := $(ROOT_DIR)/src

DETECTED_NVCC := $(shell command -v nvcc 2>/dev/null)
ifneq ($(strip $(DETECTED_NVCC)),)
DEFAULT_CUDA_HOME := $(patsubst %/bin/nvcc,%,$(DETECTED_NVCC))
else
DEFAULT_CUDA_HOME := /usr/local/cuda
endif

UNAME_S := $(shell uname -s 2>/dev/null || echo Linux)
UNAME_M := $(shell uname -m 2>/dev/null || echo x86_64)
IS_MACOS := $(if $(filter Darwin,$(UNAME_S)),1,)
IS_WINDOWS := $(if $(or $(filter Windows_NT,$(OS)),$(findstring MINGW,$(UNAME_S)),$(findstring MSYS,$(UNAME_S)),$(findstring CYGWIN,$(UNAME_S))),1,)
IS_X86_64 := $(if $(filter x86_64 amd64 AMD64,$(UNAME_M)),1,)
EXEEXT := $(if $(IS_WINDOWS),.exe,)

CUDA_HOME ?= $(DEFAULT_CUDA_HOME)
NVCC ?= $(CUDA_HOME)/bin/nvcc
PORTABLE ?= 0
CPU_ONLY ?= $(if $(or $(IS_MACOS),$(IS_WINDOWS)),1,0)
GIT ?= git
INSTALL ?= install
INSTALL_COMPAT_SYMLINK ?= 0
PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin

ifeq ($(origin BUILD),undefined)
BUILD := $(ROOT_DIR)/obj/supermuscle
TARGET ?= $(ROOT_DIR)/bin/supermuscle$(EXEEXT)
endif
OBJ := $(abspath $(BUILD))
HOST := $(OBJ)/host
HOST_CPU := $(OBJ)/host_cpu
CLI := $(OBJ)/cli
DEVICE := $(OBJ)/gpu
INTEGRATION := $(OBJ)/integration
TARGET ?= $(OBJ)/supermuscle$(EXEEXT)
ifeq ($(and $(if $(IS_WINDOWS),,1),$(filter supermuscle,$(notdir $(TARGET)))),supermuscle)
COMPAT_SYMLINK := $(dir $(TARGET))muscle
endif

PROJECT_SOURCES := $(shell sed -n 's/.*<ClCompile Include="\([^"]*\.cpp\)".*/\1/p' "$(SRC_DIR)/muscle.vcxproj")
ifeq ($(strip $(PROJECT_SOURCES)),)
$(error No host sources found in $(SRC_DIR)/muscle.vcxproj)
endif

# A standalone install copies the last build, including its CPU/CUDA and architecture choices.
INSTALL_DEPS := $(TARGET)
ifeq ($(MAKECMDGOALS),install)
ifneq ($(wildcard $(TARGET)),)
INSTALL_DEPS :=
endif
endif
NEEDS_BUILD := $(filter-out clean help install,$(or $(MAKECMDGOALS),all)) $(if $(filter install,$(MAKECMDGOALS)),$(INSTALL_DEPS))
ifneq ($(strip $(NEEDS_BUILD)),)
ifneq ($(CPU_ONLY),1)
ifeq ($(wildcard $(NVCC)),)
$(error CUDA compiler not found at '$(NVCC)'. Set CUDA_HOME=/path/to/cuda to build the unified CPU+GPU binary, or run 'make CPU_ONLY=1' for a pure CPU build)
endif
SUPPORTED_SMS := $(patsubst sm_%,%,$(shell "$(NVCC)" --list-gpu-code))
ifneq ($(strip $(CUDA_ARCHS)),)
BUILD_SMS := $(filter $(SUPPORTED_SMS),$(CUDA_ARCHS))
else ifneq ($(strip $(CUDA_ARCH)),)
BUILD_SMS := $(filter $(SUPPORTED_SMS),$(CUDA_ARCH))
else ifeq ($(PORTABLE),1)
BUILD_SMS := $(filter $(SUPPORTED_SMS),75 80 86 89 90 100 120)
else
LOCAL_SM := $(or $(shell nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null | sed -n '1{s/^ *\([0-9][0-9]*\)\.\([0-9]\) *$$/\1\2/p;}'),80)
# If the installed compiler predates the GPU, its newest compatible PTX can JIT.
BUILD_SMS := $(shell printf '%s\n' $(SUPPORTED_SMS) | awk '/^[0-9]+$$/ && $$1 <= $(LOCAL_SM)' | sort -n | tail -1)
endif
ifeq ($(strip $(BUILD_SMS)),)
$(error No requested SM target is supported by $(NVCC) (supported: $(SUPPORTED_SMS)))
endif
BUILD_SMS := $(shell printf '%s\n' $(BUILD_SMS) | sort -nu)
PTX_SM := $(lastword $(BUILD_SMS))
endif
endif

HOST_OBJECTS := $(addprefix $(HOST)/,$(PROJECT_SOURCES:.cpp=.o))
CPU_OBJECTS := $(addprefix $(HOST_CPU)/,$(PROJECT_SOURCES:.cpp=.o))
CLI_OBJECTS := $(addprefix $(CLI)/,dispatch.o on_demand.o)
GPU_HOST_OBJECTS := $(addprefix $(DEVICE)/,cuda_core.o cuda_pairs.o large_consistency_host.o large_buildpost_host.o cuda_pprog_host.o cuda_small_clusters.o cuda_usorter_host.o cuda_transaln_host.o cuda_clustering.o)
GPU_KERNEL_OBJECTS := $(addprefix $(DEVICE)/,cuda_posteriors.o cuda_consistency.o cuda_consistency_index.o large_consistency.o large_buildpost.o cuda_pprog.o cuda_usorter.o cuda_transaln.o)
GPU_OBJECTS := $(GPU_HOST_OBJECTS) $(GPU_KERNEL_OBJECTS)
PATCHED := $(addprefix $(HOST)/,mpcflat.o getpostpairsalignedflat.o uclust.o buildpostflat.o usorter.o eacluster.o eadistmx.o alnmsasflat.o pprog2.o alnalnsflat.o transaln.o super5.o refineflat.o super4.o derep.o upgma5.o align.o usage.o)

ifeq ($(PORTABLE),1)
  ifdef IS_X86_64
    ARCH_FLAGS ?= -march=x86-64-v3
  else
    ARCH_FLAGS ?=
  endif
else ifdef IS_MACOS
  ifdef IS_X86_64
    ARCH_FLAGS ?= -march=native
  else
    ARCH_FLAGS ?=
  endif
else
  ARCH_FLAGS ?= -march=native
endif

ifdef IS_MACOS
  ifeq ($(shell echo 'int main(){return 0;}' | $(CXX) -x c++ -fopenmp - -o /dev/null 2>/dev/null && echo ok),ok)
    OMP_FLAGS ?= -fopenmp
    OMP_LDFLAGS ?=
  else ifneq ($(wildcard /opt/homebrew/opt/libomp/include/omp.h),)
    OMP_FLAGS ?= -Xpreprocessor -fopenmp -I/opt/homebrew/opt/libomp/include
    OMP_LDFLAGS ?= -L/opt/homebrew/opt/libomp/lib -lomp
  else ifneq ($(wildcard /usr/local/opt/libomp/include/omp.h),)
    OMP_FLAGS ?= -Xpreprocessor -fopenmp -I/usr/local/opt/libomp/include
    OMP_LDFLAGS ?= -L/usr/local/opt/libomp/lib -lomp
  else
    OMP_FLAGS ?= -fopenmp
    OMP_LDFLAGS ?=
  endif
else
  OMP_FLAGS ?= -fopenmp
  OMP_LDFLAGS ?=
endif

ifdef IS_WINDOWS
  WIN_STATIC_LDFLAGS ?= -static-libgcc -static-libstdc++ -Wl,-Bstatic -lgomp -lpthread -Wl,-Bdynamic
  LDLIBS_CPU ?= $(OMP_LDFLAGS) $(WIN_STATIC_LDFLAGS) -lpsapi -pthread
else ifdef IS_MACOS
  LDLIBS_CPU ?= $(OMP_LDFLAGS) -ldl -pthread
else
  LDLIBS_CPU ?= $(OMP_LDFLAGS) -ldl -lrt -pthread
endif

CXXFLAGS += -std=c++14 -O3 -g -ffast-math $(ARCH_FLAGS) -DNDEBUG $(OMP_FLAGS)
NVFLAGS := -O3 -lineinfo -std=c++14 -I$(GPU_DIR) -diag-suppress 186,815 $(foreach sm,$(BUILD_SMS),-gencode arch=compute_$(sm),code=sm_$(sm)) -gencode arch=compute_$(PTX_SM),code=compute_$(PTX_SM)

.PHONY: all clean install help FORCE
.DELETE_ON_ERROR:
all: $(TARGET)

ifeq ($(CPU_ONLY),1)
CPPFLAGS += -I$(SRC_DIR)

$(TARGET): $(CPU_OBJECTS) $(OBJ)/build-mode.txt
	@mkdir -p "$(dir $@)"
	$(CXX) $(CXXFLAGS) $(CPU_OBJECTS) $(LDLIBS_CPU) -o $@
	$(if $(COMPAT_SYMLINK),ln -sf "$(notdir $@)" "$(COMPAT_SYMLINK)")

$(CPU_OBJECTS): $(OBJ)/build-mode.txt
$(HOST_CPU)/myutils.o: CPPFLAGS := -I$(OBJ) $(CPPFLAGS)
$(HOST_CPU)/myutils.o: $(SRC_DIR)/myutils.cpp $(OBJ)/gitver.txt | $(HOST_CPU)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"

$(HOST_CPU)/%.o: $(SRC_DIR)/%.cpp | $(HOST_CPU)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"

-include $(CPU_OBJECTS:.o=.d)
else
CPPFLAGS += -I$(SRC_DIR) -I$(GPU_DIR)

$(TARGET): $(HOST_OBJECTS) $(CLI_OBJECTS) $(GPU_OBJECTS) $(GPU_DIR)/on_demand.ld $(OBJ)/build-mode.txt
	@mkdir -p "$(dir $@)"
	$(CXX) $(CXXFLAGS) $(HOST_OBJECTS) $(CLI_OBJECTS) $(GPU_OBJECTS) -Wl,-T,$(GPU_DIR)/on_demand.ld -L$(CUDA_HOME)/lib64 -L$(CUDA_HOME)/lib -lcudart_static -ldl -lrt -pthread -o $@
	$(if $(COMPAT_SYMLINK),ln -sf "$(notdir $@)" "$(COMPAT_SYMLINK)")

# Apply strict zero-fuzz integration patches into private build-tree copies.
$(INTEGRATION)/%.cpp: $(SRC_DIR)/%.cpp $(GPU_DIR)/integration/%.patch | $(INTEGRATION)
	sed 's/\r$$//' "$<" > "$@.tmp"
	sed 's/\r$$//' "$(word 2,$^)" > "$@.patch.tmp"
	if patch --batch --forward --fuzz=0 --no-backup-if-mismatch --reject-file=- "$@.tmp" "$@.patch.tmp"; then rm -f "$@.patch.tmp" && mv -f "$@.tmp" "$@"; else rm -f "$@.tmp" "$@.patch.tmp"; exit 1; fi

$(INTEGRATION)/myutils.cpp: $(SRC_DIR)/myutils.cpp | $(INTEGRATION)
	cp "$<" "$@"
$(INTEGRATION)/myopts.h: $(GPU_DIR)/integration/myopts.h | $(INTEGRATION)
	cp "$<" "$@"

$(HOST_OBJECTS) $(CLI_OBJECTS) $(GPU_HOST_OBJECTS): $(OBJ)/build-mode.txt
# Reuse the stock option parser with its extra option list in the build tree.
$(HOST)/myutils.o: CPPFLAGS := -I$(OBJ) -I$(ROOT_DIR) $(CPPFLAGS)
$(HOST)/myutils.o: $(INTEGRATION)/myutils.cpp $(INTEGRATION)/myopts.h $(OBJ)/gitver.txt | $(HOST)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"

$(HOST)/main.o: CPPFLAGS += -DMUSCLE_CUDA_UNIFIED -DMyCmdLine=ParseBackendOptions -DCheckUsedOpts=FinishBackendOptions
$(HOST)/main.o $(HOST)/align.o $(HOST)/super5.o: $(GPU_DIR)/Makefile
$(PATCHED): $(HOST)/%.o: $(INTEGRATION)/%.cpp | $(HOST)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"
$(HOST)/calcpost.o: $(GPU_DIR)/reference_post.cpp | $(HOST)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"
$(HOST)/consflat.o: $(GPU_DIR)/bridge_schedule.cpp | $(HOST)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"
$(HOST)/%.o: $(SRC_DIR)/%.cpp | $(HOST)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"

$(CLI)/%.o: $(GPU_DIR)/%.cpp | $(CLI)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"

# Initializers from every object in this directory are opt-in via on_demand.ld.
$(GPU_OBJECTS): $(GPU_DIR)/Makefile
$(GPU_KERNEL_OBJECTS): $(OBJ)/cuda-archs.txt
$(OBJ)/cuda-archs.txt: FORCE | $(OBJ)
	@printf '%s\n' "$(BUILD_SMS)" > "$@.tmp"
	@if cmp -s "$@.tmp" "$@"; then rm -f "$@.tmp"; else mv -f "$@.tmp" "$@"; fi
$(DEVICE)/%.o: CPPFLAGS += -I$(CUDA_HOME)/include -DCUDA_API_PER_THREAD_DEFAULT_STREAM
$(DEVICE)/%.o: $(GPU_DIR)/%.cpp | $(DEVICE)
	$(COMPILE.cpp) -MMD -MP "$<" -o "$@"
$(DEVICE)/%.o: $(GPU_DIR)/%.cu | $(DEVICE)
	$(NVCC) $(NVFLAGS) --default-stream per-thread -MMD -MP -c "$<" -o "$@"

-include $(HOST_OBJECTS:.o=.d) $(CLI_OBJECTS:.o=.d) $(GPU_OBJECTS:.o=.d)
endif

$(OBJ) $(HOST) $(HOST_CPU) $(CLI) $(DEVICE) $(INTEGRATION):
	mkdir -p "$@"

FORCE:
$(OBJ)/build-mode.txt: FORCE | $(OBJ)
	@printf 'CPU_ONLY=%s ARCH_FLAGS=%s\n' "$(CPU_ONLY)" "$(ARCH_FLAGS)" > "$@.tmp"
	@if cmp -s "$@.tmp" "$@"; then rm -f "$@.tmp"; else mv -f "$@.tmp" "$@"; fi

GIT_REV := $(shell $(GIT) -C "$(ROOT_DIR)" rev-parse --short HEAD 2>/dev/null)
GIT_DIRTY := $(if $(strip $(GIT_REV)),$(if $(strip $(shell $(GIT) -C "$(ROOT_DIR)" status --porcelain --untracked-files=no 2>/dev/null)),-dirty))
$(OBJ)/gitver.txt: FORCE | $(OBJ)
	@printf '"%s"\n' "$(if $(strip $(GIT_REV)),$(GIT_REV)$(GIT_DIRTY),release)" > "$@.tmp"
	@if cmp -s "$@.tmp" "$@"; then rm -f "$@.tmp"; else mv -f "$@.tmp" "$@"; fi

install: $(INSTALL_DEPS)
ifeq ($(INSTALL_COMPAT_SYMLINK),1)
	@dest="$(DESTDIR)$(BINDIR)/muscle"; if test -e "$$dest" && ! test -L "$$dest"; then \
		echo "Refusing to replace existing non-symlink $$dest" >&2; exit 1; fi
endif
	$(INSTALL) -d "$(DESTDIR)$(BINDIR)"
	$(INSTALL) -m 0755 "$(TARGET)" "$(DESTDIR)$(BINDIR)/$(notdir $(TARGET))"
ifeq ($(INSTALL_COMPAT_SYMLINK),1)
	$(if $(COMPAT_SYMLINK),rm -f "$(DESTDIR)$(BINDIR)/muscle" && ln -s "$(notdir $(TARGET))" "$(DESTDIR)$(BINDIR)/muscle")
endif

clean:
	rm -rf "$(OBJ)" "$(TARGET)" $(if $(COMPAT_SYMLINK),"$(COMPAT_SYMLINK)")

.PHONY: test-gpu
test-gpu: $(TARGET)
	@command -v nvidia-smi >/dev/null 2>&1 || { echo "supermuscle: test-gpu requires an NVIDIA GPU (nvidia-smi not found)" >&2; exit 1; }
	python3 "$(ROOT_DIR)/test_scripts/check_release_cli.py" "$(TARGET)"
	MUSCLE_CUDA_FORCE_BUILDPOST=1 python3 "$(ROOT_DIR)/test_scripts/check_cuda_protein.py" \
		"$(TARGET)" "$(TARGET)" align "$(ROOT_DIR)/test_data/fa/BB11005" --threads 4 --require-device-work
	"$(TARGET)" -super5 "$(ROOT_DIR)/examples/demo.fa" -gpu -t 4 -o "$(OBJ)/demo_gpu.afa"
	@test -s "$(OBJ)/demo_gpu.afa"
	@rm -f "$(OBJ)/demo_gpu.afa"
	@echo "SuperMUSCLE GPU validation passed."

help:
	@echo "SuperMUSCLE build targets:"
	@echo "  all       Build $(TARGET) (default: unified CPU + CUDA executable$(if $(COMPAT_SYMLINK), + $(COMPAT_SYMLINK) symlink))"
	@echo "  install   Install executable to \$$(DESTDIR)\$$(BINDIR) (PREFIX=$(PREFIX))"
	@echo "  test-gpu  Run CLI, CPU/CUDA byte-parity, and -gpu smoke checks on an NVIDIA GPU host"
	@echo "  clean     Remove build directory ($(OBJ)) and $(TARGET)"
	@echo "  help      Show this help message"
	@echo ""
	@echo "Variables:"
	@echo "  CUDA_HOME=/path/to/cuda  CUDA Toolkit root (current: $(CUDA_HOME))"
	@echo "  CUDA_ARCH=80             Override local GPU detection (headless default: 80)"
	@echo "  CUDA_ARCHS='75 80 89'    Build supported targets plus PTX for the highest"
	@echo "  PORTABLE=1               Build portable AVX2/FMA (-march=x86-64-v3 on x86_64) + mainstream CUDA targets (75..120)"
	@echo "  ARCH_FLAGS=...           Override CPU arch flags (default: -march=native on x86_64, empty on macOS ARM64)"
	@echo "  CPU_ONLY=1               Build pure CPU executable without CUDA Toolkit (default on macOS/Windows)"
	@echo "  INSTALL_COMPAT_SYMLINK=1 Install the optional muscle symlink"
	@echo "  PREFIX=/usr/local        Installation prefix"
	@echo "  DESTDIR=                 Optional staging root for packaging"
