
---
License: Copyright © 2026 Durham University, SHAREing Project, MIT Licensed
Creator: Andrew Naden
Contributors: Andrew Naden; Ananya Gangopadhyay
Summary: Pre-assessment report of QuEST (CPU)
---

# <img src='./images/logo.svg' width=90 style="vertical-align:middle" alt="SHAREing logo"/> SHAREing: Pre-assessment report template

A external submission of [QuEST](https://quest.qtechtheory.org/) (Github [here](https://github.com/QuEST-Kit/QuEST/tree/main)), version `v.4.3.0` using the `qft` benchmark (specified in the GitHub issue [here](https://github.com/QuEST-Kit/QuEST/pull/726)) was made on the 20th of August 2026 to the SHAREing team at Durham.

This assessment is performed by Thomas Flynn of Durham University between the 13th of October 2026 and the 21st of October 2026.

## Disclaimers

1. This report is not a commentary on code quality, but an indicator of the quality of the current SHAREing testing
   methodology as of 14/10/26.
2. The pre-assessment is only a preliminary assessment of submission suitability and does not guarantee a full
   assessment. It will be provided to the submitter indicating if the full assessment will be undertaken or detail
   reasons for rejection.

## Table of contents

- [SHAREing: Pre-assessment report template](#-shareing-pre-assessment-report-template)
  - [Disclaimers](#disclaimers)
  - [Table of contents](#table-of-contents)
  - [2. Benchmark setup](#2-benchmark-setup)
    - [2.1 Fetch and build program](#21-fetch-and-build-program)
    - [2.2 Fetch and run benchmark](#22-fetch-and-run-benchmark)
    - [2.3 Reference architecture](#23-reference-architecture)
  - [3. Description of working environment](#3-description-of-working-environment)
    - [3.1 Hardware information](#31-hardware-information)
    - [3.2 Libraries and modules](#32-libraries-and-modules)
    - [3.3 Assessment tools](#33-assessment-tools)
  - [4. Compiler setup and optimisations](#4-compiler-setup-and-optimisations)
  - [5. Computational complexity and scaling](#5-computational-complexity-and-scaling)
  - [6. Memory, storage and I/O](#6-memory-storage-and-io)
  - [7. Additional comments from submitter](#7-additional-comments-from-submitter)
  - [8. Pre-assessment outcome](#8-pre-assessment-outcome)

## 2. Benchmark setup

### 2.1 Fetch and build program

The submitter has requested an assessment of **QuEST**, version **v4.3.0**. It can be fetched/installed as follows:

```bash
git clone https://github.com/QuEST-Kit/QuEST.git --branch v4.3.0
```
The CPU version can be built, starting in the `QuEST` directory, as follows
```bash
mkir build && cd build

# configure 
cmake .. -D CMAKE_BUILD_TYPE=Release -D QUEST_BUILD_TESTS=OFF

# build
cmake --build . --parallel
```
We can also add options to the configuration statement to configure MPI `-D QUEST_ENABLE_MPI=ON`, OpenMP `-D QUEST_ENABLE_OMP=ON`, and BMI2 `-D QUEST_ENABLE_BMI2=ON`. We note that we had to specify the MPI compilers in the configuration with the `-D CMAKE_C_COMPILER=mpicc -D CMAKE_CXX_COMPILER=mpicxx` flags, otherwise we are missing the `mpi.h` file. By default this will generate a `min_example` code which can be used to check the installation.

### 2.2 Fetch and run benchmark

The `qft.cpp` benchmark is hosted on a GitHub issue, linked [here](https://github.com/QuEST-Kit/QuEST/pull/726), and listed below
```cpp
#include <iostream>
#include <chrono>
#include "quest.h"

#if QUEST_COMPILE_MPI
#include <mpi.h>
#endif

int main (int argc, char * argv[])
{
  std::chrono::time_point<std::chrono::steady_clock> t_start, t_stop;
  std::chrono::duration<double> t_elapsed;
  int nqubits = 4;

  initQuESTEnv();

#if QUEST_COMPILE_MPI
  int rank;
  MPI_Comm_rank(MPI_COMM_WORLD, &rank);
#endif

  // read in nqubits if provided
  if (argc < 2) {
#if QUEST_COMPILE_MPI
    if (!rank)
#endif
    std::cout << "nqubits argument not provided, running QFT on 4 qubits.\n" << std::endl;
  } else {
    nqubits = std::atoi(argv[1]);

    if (nqubits < 1 || nqubits > 44) {
#if QUEST_COMPILE_MPI
      if (!rank) {
#endif
      std::cout << "Invalid nqubits value provided: " << nqubits << "\n";
      std::cout << "Please provide a value of nqubits between 1 and 44." << std::endl;
#if QUEST_COMPILE_MPI
      }
#endif
      finalizeQuESTEnv();
      return EXIT_FAILURE;
    }

#if QUEST_COMPILE_MPI
    if (!rank)
#endif
    std::cout << "QFT will be run on " << nqubits << " qubits.\n" << std::endl;
  }

  reportQuESTEnv();

  Qureg qureg = createQureg(nqubits);

  initZeroState(qureg);

#if QUEST_COMPILE_MPI
  if (!rank)
#endif
  std::cout << "State initialised, running first QFT." << std::endl;

#if QUEST_COMPILE_MPI
  MPI_Barrier(MPI_COMM_WORLD);
#endif
  t_start = std::chrono::steady_clock::now();

  // apply QFT
  // every amplitude should equal 1 / sqrt(2^nqubits)
  // a.k.a. the Plus State (as in initPlusState)
  applyFullQuantumFourierTransform(qureg, false);

#if QUEST_COMPILE_MPI
  MPI_Barrier(MPI_COMM_WORLD);
#endif
  t_stop = std::chrono::steady_clock::now();

  reportQureg(qureg);

  t_elapsed = t_stop - t_start;

#if QUEST_COMPILE_MPI
  if (!rank) {
#endif
  std::cout << "First QFT runtime: " << t_elapsed.count() << "\n"  << std::endl;

  std::cout << "Running second QFT." << std::endl;
#if QUEST_COMPILE_MPI
  }
#endif

#if QUEST_COMPILE_MPI
  MPI_Barrier(MPI_COMM_WORLD);
#endif
  t_start = std::chrono::steady_clock::now();

  // applyQFT again
  // the result should be the all 0 state
  applyFullQuantumFourierTransform(qureg, false);

#if QUEST_COMPILE_MPI
  MPI_Barrier(MPI_COMM_WORLD);
#endif
  t_stop = std::chrono::steady_clock::now();

  reportQureg(qureg);

  t_elapsed = t_stop - t_start;

#if QUEST_COMPILE_MPI
  if (!rank)
#endif
  std::cout << "Second QFT runtime: " << t_elapsed.count() << std::endl;

  destroyQureg(qureg);

  finalizeQuESTEnv();

  return 0;
}
```
We place the `qft.cpp` file in the main `QuEST` directory, taking care when building to specify this file in our configuration with the giving an overall configuration state of
```bash
cmake .. -D CMAKE_BUILD_TYPE=Release -D QUEST_BUILD_TESTS=OFF -D QUEST_ENABLE_BMI2=ON -D QUEST_ENABLE_OMP=ON -D QUEST_ENABLE_MPI=ON -D CMAKE_C_COMPILER=mpicc -D CMAKE_CXX_COMPILER=mpicxx -D USER_SOURCE_NAMES=qft.cpp -D USER_OUTPUT_EXE_NAME=qft
```
which will give the `qft` executable in the `QuEST/build` directory.

The benchmark just takes in the number of qubits, i.e., a 20 qubit problem runs as
```bash
cd QuEST/build
./qft 20
```
Likewise, with hybrid MPI+OpenMP parallelism we have
```bash
cd QuEST/build
export OMP_NUM_THREADS=4
mpirun -n 2 ./qft 20
```
running on two MPI ranks with 4 threads each.

### 2.3 Reference architecture

## 3. Description of working environment

### 3.1 Hardware information

The DINE2 system based at Durham University was used for this assessment, which is a component of the HPC Hardware Lab @ Durham. However, the individual `gi001` node was used for compilation as this is also an Intel SapphireRapids chip allowing for compilation on the same architecture as DINE.

The hardware details for DINE2 are [available at](https://cosma.readthedocs.io/en/latest/dine2.html). This information is corroborated by running
`cat /proc/cpuinfo` on one of the compute nodes via an interactive session. There are 8 compute nodes on the
system:

| Specification             | Per node                                                                                  |
|---------------------------|-------------------------------------------------------------------------------------------|
| Processors                | 2 $\times$ Intel(R) Xeon(R) Gold 6430 (Intel Sapphire Rapids)                             |
| GPUs                      | 8 $\times$ Nvidia A30 24GB (unused here)                                                  |
| Clock speed / CPU         | min 800MHz, max 3400MHz                                                                   |
| Sockets                   | 2                                                                                         |
| Cores / socket            | 32                                                                                        |
| NUMA domains / socket     | 1                                                                                         |
| Multithreading            | Enabled, 2 threads per core                                                               |
| L1/L2 Cache size / core   | 48 KB L1, 2 MB L2                                                                         |
| L3 Cache size / 32 cores  | 60 MB                                                                                     |
| RAM                       | 2TB                                                                                       |
| Interconnect              | Infiniband (CerIO composability fabric, allowing GPUs to be added to servers upon demand) |

### 3.2 Libraries and modules

In order to build the CPU version on the assessment system, the gi001 node of the Durham Hardware Lab, we need to load the following modules:

```bash
module load gnu_comp/14.1.0 openmpi/5.0.3
```
with CMake 3.31.8 for the build.

### 3.3 Assessment tools

1. likwid 5.5.1
2. GNU time (/usr/bin/time)

## 4. Compiler setup and optimisations

The CMake configuration and build instructions above give the following compiler flags for the CPU build
```
-O3 -DNDEBUG
```

## 5. Computational complexity and scaling

The number of qubits scales the problem and can be varied to increase the problem size for scaling tests. From the submission form we have: *Scaling is driven by volume of memory to hold a larger matrix that represents the quantum computer by increasing the number of qubits the size of the matrix doubles. Gate operations of a quantum circuit usually only operate on a tiny fraction of the circuit so floating point intensity is low. The capability to simulate large number of qubits not the number of cores available to operate on the matrix is the driving motivation. Exploring if weak scaling makes sense here would be interesting.*

Previous studies on scaling and performance are given in a GitHub issue linked [here](https://github.com/QuEST-Kit/QuEST/pull/726#issuecomment-4718718712) and a scaling analysis on ARCHER2 is included in the paper linked [here](https://arxiv.org/abs/2308.07402).https://github.com/QuEST-Kit/QuEST/blob/main/docs/cmake.md

## 6. Memory, storage and I/O

A test run of 29 qubits used approximately 8.4GB of RAM, and as described above we can expect the memory footprint to approximately double for every additional qubit. The submitter explained we should be able to fit a 32 qubit within a 256GB RAM machine, which appears to be consist with our observations.

No I/O is considered here unless, as the submitter notes, check pointing and restart features are explored. Initially we leave this is as out-of-scope.

## 7. Additional comments from submitter

No further comments.

## 8. Pre-assessment outcome

The submitted program suitable to proceed to a high-level assessment.

---
License: Copyright © 2026 Durham University, SHAREing Project, MIT Licensed
Creator: Emily Wilkinson
Contributors: Emily Wilkinson, Ananya Gangopadhyay
Summary: High-level assessment report of QuEST
---

# <img src='./images/logo.svg' width=90 style="vertical-align:middle" alt="SHAREing logo"/>SHAREing: High-level performance assessment report template

As recommended in the [pre-assessment](pre-assessment-report.md), the high-level assessment was performed by Thomas Flynn between the 15/10/26 and 28/10/26.

The submitter has specified that out of the five performance dimensions, the ones relevant to this assessment and benchmark are:
- [x] [Core-level assessment](#2-core-level-assessment)
- [x] [Intra-node assessment](#3-intra-node-assessment)
- [x] [Inter-node assessment](#4-inter-node-assessment)
- [ ] [GPU-performance assessment](#5-gpu-performance-assessment) (Currently underway)

We provide brief explanations of the high-level metrics in their relevant sections. However, for a more detailed
description, please refer to Chapter 5 in
the [performance assessment guidebook](https://shareing-dri.github.io/assets/pdfs/perf_analysis_workbook_brief.pdf).

## Table of contents

- [SHAREing: High-level performance assessment report template](#shareing-high-level-performance-assessment-report-template)
    - [Table of contents](#table-of-contents)
    - [1. Setup Details](#1-setup-details)
        - [1.1 Programming model](#11-programming-model)
        - [1.2 SLURM configuration](#12-slurm-configuration)
        - [1.3 Base input](#13-base-input)
    - [2. Core-level assessment](#2-core-level-assessment)
    - [3. Intra-node assessment](#3-intra-node-assessment)
    - [4. Inter-node assessment](#4-inter-node-assessment)
    - [5. GPU-performance assessment](#5-gpu-performance-assessment)
    - [6. I/O Assessment](#6-io-assessment)
    - [7. Summary](#7-summary)
    - [8. High-level assessment outcome](#8-high-level-assessment-outcome)

## 1. Setup Details

As the code was [successfully compiled on gi001](pre-assessment-report-CPU.md#3-description-of-working-environment) during the pre-assessment, though DINE2 was used for the high-level assessment using the same setup, compilers and modules as described [there](pre-assessment-report-CPU.md#3-compiler-setup-and-optimisations).

### 1.1 Programming model

The compiled code uses OpenMP+MPI for both intra-node and inter-node runs. The submitter indicated a one MPI rank per NUMA domain preference if NUMA awareness is specified.

### 1.2 SLURM configuration
All analyses were performed on an exclusive node on DINE2 with the following example configuration of 2 MPI ranks with 16 OpenMP threads each

```bash
#SBATCH --partition=dine2
#SBATCH --account=do015

#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=16
#SBATCH --nodes=1
#SBATCH --exclusive
```
For intra-node runs, the `--ntasks-per-node` and `--cpus-per-task` values are set to the number of MPI ranks and OpenMP threads respectively. For inter-node runs, the `--nodes` value is varied.

We control thread/rank affinity and placement via `likwid-mpirun` as follows
```bash
likwid-mpirun -np 2 -mpi openmpi -nperdomain S:1 -t 32 -d ./qft 29
```
This will assign an MPI rank per socket - i.e., 2 ranks for this dual socket system - and associate 32 pinned threads to each rank.

### 1.3 Base input
The following is the input configuration used for serial runs:

```bash
./qft 29
```

## 2. Core-level assessment

For a high-level analysis of a single core's performance, we look for the floating-point operation rate compared to the theoretical rate, $R^{core}\_{theoretical}$ for a core. The hardware capabilities were determined with `likwid-bench` pinned to a single core on the first socket of a node:
```bash
likwid-bench -t peakflops -w S0:24kB:1
```
where we have used the "half of the L1 cache" rule-of-thumb.

To analyse the performance of a single core, the code was run on one rank and thread with `likwid-perfctr` to get the observed floating point rate, with the [serial input indicated earlier](#13-base-input):

```bash
# Change accordingly for the code being assessed
likwid-perfctr -f -C 0 -g FLOPS_DP ./qft 29
```

Despite running on a single core, the job was given access to an exclusive node with all cores. Note that this run was a truly serial configuration of the code with no MPI or OpenMP capabilities enabled. 

|       Metric               | MFLOPS    |
| -------------------------- | --------- |
| $R^{core}\_{theoretrical}$ | 6780.01   |
| $R^{core}\_{observed}$     | 1796.1881 |

However, with the `BMI2` option enabled we get 

|       Metric               | MFLOPS    |
| -------------------------- | --------- |
| $R^{core}\_{theoretrical}$ | 6757.06   |
| $R^{core}\_{observed}$     | 2165.9999 |

Note the $R^{core}\_{theoretrical}$ differs simply because of inherent variability with the system. Hence, we proceed with the `BMI2` option enabled.

Based on these results, we determined that this software has a score of $C^{core} = \frac{R_{observed}}{R_{theoretical}}\approx$ 0.32. As per the rubric, the metric is classified as follows:

| Peak FLOPS proportion | Description | Score |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----- |
| $C_{core} \ge$ 0.8 | <span style="background-color: #0080005f">Core performance does not require further analysis.</span> | |
| 0.8 $\gt C_{core} \ge$ 0.6 | <span style="background-color: #ffff005c">Core performance may require further analysis as it may not be effectively using the hardware to its maximum potential.</span> | |
| 0.6 $\gt C_{core}$ | <span style="background-color: #ff00004e">Core performance requires in-depth analysis.</span> | $C_{core} \approx$ 0.32 |

Whilst this is higher than the $\approx$ 0.26 without the `BMI2` option enabled, this metric shows that the code achieves less than 60% of a single core's achievable peak performance, indicating that this aspect requires deeper analysis.

## 3. Intra-node assessment

For a high-level analysis of the intra-node performance, we perform a strong scaling by fixing the problem size and increasing core allocation. Note, the benchmark by default performs two runs and times them internally. We check that these times are consistent and then use the second runtime (in seconds) as our **Time** data below.

|   # Cores/threads | Ranks |   Time (s) |   Parallel efficiency (%) |
|------------------:|------:|-----------:|--------------------------:|
|                 1 |     1 |   399.911  |                  1        |
|                 2 |     1 |   205.886  |                  0.971195 |
|                 4 |     1 |   106.072  |                  0.942546 |
|                 8 |     1 |    60.8454 |                  0.821572 |
|                16 |     1 |    36.7202 |                  0.680673 |
|                32 |     1 |    26.5177 |                  0.471278 |
|                32 |     2 |    21.196  |                  0.294801 |

<img src='images/intranode.png' width=500 alt="Intranode performance"/>

For this scaling we follow the submitter's advice and increase the thread count
until we have filled one NUMA domain (32 cores) and then continue to scale by
assigning a MPI rank to the next NUMA domain. For this system, each socket of a
dual socket node is a single NUMA domain.  The 80% threshold is at 8 core and
the 60% threshold is at 16 cores. As a proportion of the number of cores
available on the node i.e. 64, the scores are:

$$
C^{80\\\%}_{intra}=\frac{p^{80\\\%}_{critical,intra}}{p_{max,intra}}=\frac{8}{64}=0.125
$$

and

$$
C^{60\\\%}_{intra}=\frac{p^{60\\\%}_{critical,intra}}{p_{max,intra}}=\frac{16}{64}=0.25
$$

| Efficiency                                                 | Description | Score |
| ---------------------------------------------------------- | ----------- | ----- |
| $C^{80\\\%}_{intra} \ge$ 0.8                                 | <span style="background-color: #0080005f">Shared memory scaling does not require further analysis.</span> |   |
| $C^{80\\\%}_{intra} \lt$ 0.8 ^ $C^{60\\\%}\_{intra} \ge$ 0.6    | <span style="background-color: #ffff005c">Shared memory scaling may require analysis; scaling performance may be impacted when porting to newer chips with more cores.</span> |   |
| otherwise                                                  | <span style="background-color: #ff00004e">Shared memory scaling requires in-depth analysis.</span> |$C^{80\\\%}_{intra} \approx$ 0.25 & $C^{60\\\%}\_{intra} \approx$ 0.125|

Based on the classification of the metrics and observations from the parallel efficiency plot, the code demonstrates unfavourable scaling within a node with this configuration. The intra-node performance therefore requires further investigation.

## 4. Inter-node assessment

The inter-node performance is measured using a combination of strong and weak
scaling analyses. For a given problem size, a strong scaling analysis is
performed over increasing node counts, with the parallel efficiency computed
with respect to the performance on a single node. When the efficiency drops
below 60%, the problem size is increased relative to the initial size. The run
is repeated with the new size for that node count, and the strong scaling
analysis is continued over the remaining node counts. The step is repeated
every time the efficiency falls below 60%.

|   # Nodes |   Time (s) | Relative problem size |   Parallel efficiency (%) |
|----------:|-----------:|----------------------:|--------------------------:|
|         1 |   21.2061  | 1.0                   |                  1        |
|         2 |   10.3774  | 1.0                   |                  1.02174  |
|         4 |    5.46812 | 1.0                   |                  0.969533 |
|         8 |   41.965   | 1.0                   |                  0.063166 |
|         8 |    6.02498 | 2.0                   |                  0.879924 |
  
<img src='images/internode.png' width=500 alt="Internode performance"/>

At 8 nodes, the parallel efficiency fell below 60% and so the problem size was
doubled. The 80% are 60% threshold are both at 8 nodes (512 cores) as this is
the maximum number of nodes on the DINE2 cluster. There is hence one jump
giving

$$
C_{inter}^{80\\\%} = | \\\{p \in \mathbb{C}_{crit}^{60\\\%}: \quad E(p, n) \geq 80\\\%\\\} | = 1.0
$$

and

$$
C_{inter}^{60\\\%} = | \\\{p \in \mathbb{C}_{crit}^{60\\\%}: \quad 80\\\% \geq E(p, n) \geq 60\\\%\\\}| = 0.0
$$

where $\mathbb{C}_{crit}^{60\\\%}$ is the set of processor counts that correspond to a jump in problem size, and $E(p, n)$ is the parallel efficiency.

| Efficiency                                                                                          | Description                                                                                                    | Score                                                                           |
|-----------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|
| $C^{80\\\%}_{inter} \ge$ 0.8 $.C\_{inter}$ ^ $C^{80\\\%}\_{inter} + C^{60\\\%}\_{inter}=C\_{inter}$ | <span style="background-color: #0080005f">Distributed memory scaling does not require further analysis.</span> | $C^{80\\\%}\_{inter} =$ 1.0 & $C^{60\\\%}\_{inter} =$ 0.0           |
| $C^{60\\\%}\_{inter} \ge$ 0.6 $.C\_{inter}$                                                         | <span style="background-color: #ffff005c">Distributed memory scaling may require further analysis.</span>      |                                                                                 |
| otherwise                                                                                           | <span style="background-color: #ff00004e">Distributed memory scaling requires in-depth analysis.</span>        |                                                                                 |

where we define $C\_{inter} = |\mathbb{C}_{crit}^{60\\\%}|$.

We note, however, a change in the output for the 8 node run at relative problem
size. We suspect this is that there is some change in the runtime potentially
as the data for each node becomes too diffuse, though we cannot verify this.
Although, this is may be the cause for the dramatic increase in runtime.
Overall, the inter-node scaling looks very good.

## 5. GPU-performance assessment

For a high-level analysis of a single GPU's performance, we look for the
floating-point operation rate compared to the theoretical rate,
$R^{GPU}_{theoretical}$ for the GPU, which can be obtained from [its
specifications](https://www.nvidia.com/en-sg/data-center/h100/).

To analyse the performance of a single GPU, the code was compiled with the
latest version of CUDA and NVHPC available on `gn004`. For this metric, the
code was run on a single GPU and assigned the [input indicated
earlier](#13-base-input), though the runtime on GPU is much shorter so we use
the largest problem we have available within our memory constraints

```txt
./qft 31
```

This analysis is pending whilst we review the GPU metric.

## 6. I/O Assessment

No I/O assessment was performed, at this time.

## 7. Summary

The following table collates the results of all above sections. These scores
are indicative only, and cannot truly be compared to one another meaningfully
without taking into account domain knowledge and methodological differences
between them.

| Result                                       | Score          | Metric result |
|----------------------------------------------|----------------|---------------|
| [Core](#2-core-level-assessment)             | 0.32           | MFLOPS        |
| [Intra-node (80%)](#3-intra-node-assessment) | 0.25           | core(s)       |
| [Inter-node (80%)](#4-inter-node-assessment) | 1.0            | node(s)       |

<img src='images/summary.png' width=500 alt="Summary"/>

## 8. High-level assessment outcome

From our high-level metrics we would recommend that the core-level performance
and intra-node require further investigation as they may be limiting the CPU
version of QuEST's performance. For core performance we would follow this up by
first analysing our options in terms of different compilers and optimisation
flags as it is possible some gains can be found here. Following this, a more
detailed look into core-level performance, likely at the kernel level, will be
performed. 

For the intra-node analysis, we have followed the recommendation of 1 rank per
NUMA domain. However, using the NUMA information from `likwid-topology` and
`numactl` we see that this dual socket Intel Sapphire Rapids node has 2 NUMA
domains across the full node. These are hence large NUMA domains and differ
from the smaller chiplet designs we see on other CPU nodes. Hence, we have two
avenues to follow next: 1. experiment with the thread and rank placement, as we
can already see from the high-level, inter-node metric that significant drops
in runtime can be found from increasing the number of MPI ranks (as the work
may be two diffuse for the OpenMP thread count); 2. experiment with differ
CPUs, as it is possible that these smaller chiplet designs (with smaller NUMA
domains) may better suit this MPI+OpenMP workload. 

Finally, clearly we are currently missing the GPU metrics (both single and
multi-GPU) from this analysis. These analyses are currently underway both for
the CUDA and HIP.

# Tailoring

We explore here briefly how we are exploiting the hardware on the test system
we are using, namely, DINE2. We can explore for the CPU variant:

* Core - we return to this
* Intra-node - the allocation of ranks and threads can be investigated as we
  have been advised to allocate 1 rank per NUMA domain
* Inter-node - the system is small so we have limited control over node
  location on switches

## Intra-node

In the high-level assessment we followed the submitters advice of allocating 1
rank per NUMA domain if NUMA awareness is switched on (which it is) or 1 rank
per socket. In the case of the nodes on DINE2, a socket is equivalent to a NUMA
domain. However, we have further controls such as allocating a single MPI rank
to the full node and scaling up the number of threads, for which we have the
strong scaling data listed below.

We have below the different scaling data
|   # Cores/threads | Ranks |   Time (s) |   Parallel efficiency (%) |
|------------------:|------:|-----------:|--------------------------:|
|                 1 |     1 |   399.911  |                  1        |
|                 2 |     1 |   205.886  |                  0.971195 |
|                 4 |     1 |   106.072  |                  0.942546 |
|                 8 |     1 |    60.8454 |                  0.821572 |
|                16 |     1 |    36.7202 |                  0.680673 |
|                32 |     1 |    26.5177 |                  0.471278 |
|                64 |     1 |    15.7298 |                  0.397247 |

All scaling data is the same as in the high-level, intra-node analysis but we
now see better scaling allocating only 1 MPI rank for the whole node with 64
threads assigned. We can see this in the strong scaling plot below which
demonstrates more favourable scaling.

<img src='images/intranode-tailor.png' width=500 alt="Intranode tailoring performance"/>

The 60% and 80% critical points do not change, hence the high-level intra-node
metrics do not change but we can see more favourable scaling for the high core
counts. As our intra-node configuration has changed, we can also now
investigate the high-level inter-node analysis to see if this has any impact.

## Inter-node

Repeating the inter-node analysis with this updated intra-node configuration we
a different scaling pattern. The parallel efficiency drops off more quickly
than with the original intra-node configuration but we no longer need to
increase the problem size at 8 nodes. We maintain, however, that the need
increase the problem size in the original inter-node analysis appears to be
artificial, i.e., the code's behaviour is not the same as the smaller core
runs. Whereas, for this new intra-node configuration, this issue appears to be
resolved.

|   # Nodes |   Time (s) | Relative problem size |   Parallel efficiency (%) |
|----------:|-----------:|----------------------:|--------------------------:|
|         1 |   16.0722  | 1.0                   |                 1         |
|         2 |    8.75535 | 1.0                   |                 0.91785   |
|         4 |    5.26717 | 1.0                   |                 0.762848  |
|         8 |    2.5946  | 1.0                   |                 0.77431   |

The inter-node scaling data is likewise presented in the figure below. We can
now scale the same problem size up to more nodes (i.e., the total 8 available)
without having the increase the problem size.

<img src='images/internode-tailor.png' width=500 alt="Internode tailoring performance"/>

We have investigated tailoring for the intra-node and inter-node. We could
continue with a core-level tailoring, however, the code already comes with
multiple suggested optimisations so we leave this for future analyses.

# Lower-level core analysis

From the high-level metrics we noted that the single core behaviour is a
potential performance issue. We here structure our lower-level analyses to
identify the possible causes.

To begin investigataing why our compute rate is lower than the potential peak,
we ask: are we hitting the memory bandwidth, or are we hitting some artificial
ceiling of compute performance? In short, is our data streaming a bottleneck,
or are their inefficiencies in our kernels? A way of making some progress with
this question is through a roofline analysis, we show in the next section.

## Roofline analysis

To gather the data for the roofline model, we need data on the hardware we are
using and to observe data on the code. To do this we use LIKWID once more with
the following commands:

```bash
likwid-bench -t peakflops -W N:1536kB:64

likwid-bench -t load -W N:2GB:64

likwid-perfctr -C E:N:64 -g MEM_DP ./qft 29
```

We can pipe the results of these commands to plain text files. The commands give us:

1. `peakflops` - the peak double-precision, scalar floating point operations per second
2. `load` - the peak memory bandwidth of the chip
3. `MEM_DP` - both the memory bandwidth and operational intensity of the application

The first two give us the necessary data to construct the roofline model of our
hardware, whilst the second two data points give us the coordinates of the
application in relation to this hardware model.

**N.B.** Whilst to this point we refer to our core-level analysis as *single
core*, here we actually perform this as a full node run as this is really the
most accurate run for the roofline analysis to be meaningful, otherwise we do
not get accurate results for the memory bandwidth.

<img src='images/roofline-quest.png' width=500 alt="Full node roofline"/>

We can see in the roofline figure above that, whilst QuEST sits under the
memory-bound portion of the roof, it stil is not entirely memory bound, i.e.,
it does not lie on the roof. Instead, it appears to be hitting some artificial
roofline. We can then ask the question, if the code appears to be hitting an
aritificial roof under the memory-bound roof, is the cache hierarchy limiting
our data streaming into the core?

## Cache hierarchies

We are building up data and to this point have investigated the floating point
efficiency, as well as the bandwidth from main memory. We want to explore the
cache hierarchy for inefficiencies and so we approach this by stepping up from
main memory through the cache levels, beginning with Level 3 (L3).

Using the command
```bash
likwid-mpirun -np 1 -mpi openmpi -nperdomain N:1 -t 64 -g L3CACHE -d ./qft 29
```
we get the following output
```bash
+---------------------------+-------------+-----------+-----------+-----------+-----------+-----------+-----------+
|           Metric          |     Sum     |    Min    |    Max    |    Avg    |  %ile 25  |  %ile 50  |  %ile 75  |
+---------------------------+-------------+-----------+-----------+-----------+-----------+-----------+-----------+
|  Runtime (RDTSC) [s] STAT |   2020.1856 |   31.5654 |   31.5654 |   31.5654 |   31.5654 |   31.5654 |   31.5654 |
| Runtime unhalted [s] STAT |   2381.2020 |   36.9994 |   38.0437 |   37.2063 |   37.1862 |   37.1961 |   37.2032 |
|      Clock [MHz] STAT     | 166060.1239 | 2592.4759 | 2609.6932 | 2594.6894 | 2594.4932 | 2594.5513 | 2594.6075 |
|          CPI STAT         |     47.3649 |    0.7277 |    0.7453 |    0.7401 |    0.7400 |    0.7403 |    0.7405 |
|    L3 request rate STAT   |      0.0507 |    0.0007 |    0.0009 |    0.0008 |    0.0008 |    0.0008 |    0.0008 |
|     L3 miss rate STAT     |      0.0449 |    0.0007 |    0.0008 |    0.0007 |    0.0007 |    0.0007 |    0.0007 |
|     L3 miss ratio STAT    |     59.0094 |    0.8832 |    0.9267 |    0.9220 |    0.9216 |    0.9221 |    0.9249 |
+---------------------------+-------------+-----------+-----------+-----------+-----------+-----------+-----------+
```
Immediately we see a very high L3 miss ratio averaging about 92% which could be
a reason for inefficient data streaming from memory through cache levels.
