# SALIDA-fuentes — versiones y citas de empresas (golandia 1091)

> 2026-12-09 11:02. Regenerable con `python investigacion/fuentes_pyl.py`. Frases copiadas de la página.


## Python: última versión (python.org/downloads)

https://www.python.org/downloads/

- «Download Python 3.15.3 Download the latest version for Windows Download Python install manager Or get the standalone installer for Python 3.15.3 Download the latest version for iOS Download the latest version for macOS Download Python 3.15.3 Download the latest version of Python Download Python 3.15»
- «3.15.3 Download the latest version for Windows Download Python install manager Or get the standalone installer for Python 3.15.3 Download the latest version for iOS Download the latest version for macOS Download Python 3.15.3 Download the latest version of Python Download Python 3.15.3 Looking for P»
- «3.14.11 Dec. 8, 2026 Download Release notes Python 3.14.10 Oct. 25, 2026 Download Release notes Python 3.14.9 Oct. 21, 2026 Download Release notes Python 3.14.8 Sept. 30, 2026 Download Release notes Python 3.14.7 Aug. 5, 2026 Download Release notes Python 3.14.6 June 10, 2026 Download Release notes»

## Python 3.15.3: el tarball y su SHA-256 (python.org)

https://www.python.org/downloads/release/python-3153/

- «(NO ENCONTRADA)»
- «56662f9aa410e047 7977b21dcda5f818 84e5e0083c915e72 59d2f4ccde4fb1a8 Android embeddable package (aarch64) Android 23.2 MB .sigstore d15c5fd798d5e159 754a75ac7a20af39 15a6204f2afa49fb c82b49eb367dbdeb Android embeddable package (x86_64) Android 23.4 MB .sigstore afa3a725a5ac5855 b266d2da4e81b839 71dcd»

## Free-threaded oficialmente soportado y su costo en un hilo (What's New 3.14)

https://docs.python.org/3.14/whatsnew/3.14.html

- «Free-threaded Python is officially supported Binary releases for the experimental just-in-time compiler Porting to Python 3.14 Changes in the Python API Changes in annotations ( PEP 649 and PEP 749 ) Implications for annotated code Implications for readers of __annotations__ Related changes from __f»
- «The performance penalty on single-threaded code in free-threaded mode is now roughly 5-10%, depending on the platform and C compiler used. From Python 3.14, when compiling extension modules for the free-threaded build of CPython on Windows, the preprocessor variable Py_GIL_DISABLED now needs to be s»

## JIT: sigue experimental, y cuánto da (What's New 3.15)

https://docs.python.org/3.15/whatsnew/3.15.html

- «experimental JIT compiler has been significantly upgraded Improved error messages Significant improvements in the standard library: PEP 799 : A dedicated profiling package for organizing Python profiling tools PEP 799 : Tachyon: High-frequency statistical sampling profiler More color New typing feat»
- «geometric mean performance improvement for the JIT over the standard CPython interpreter built with all optimizations enabled on x86-64 Linux. On AArch64 macOS, the JIT has an 11-12% speedup over the tail calling interpreter with all optimizations enabled. The speedups for JIT builds versus no JIT b»

## YouTube: front-end en Python y Grumpy, Python sobre Go (Google Open Source Blog, 4-ene-2017)

https://opensource.googleblog.com/2017/01/grumpy-go-running-python.html

- «The front-end server that drives youtube.com and YouTube’s APIs is primarily written in Python, and it serves millions of requests per second! YouTube’s front-end runs on CPython 2.7, so we’ve put a ton of work into improving the runtime and adapting our application to work optimally within it. Thes»
- «it's very difficult to make concurrent workloads perform well on CPython. To solve this problem, we investigated a number of other Python runtimes. Each had trade-offs and none solved the concurrency problem without introducing other issues. So we asked ourselves a crazy question: What if we were to»
- «Go seemed like an obvious choice of platform since its operational characteristics align well with our use case (e.g. lightweight threads). We wanted first class language interoperability and Go’s powerful runtime type reflection system made this straightforward. Python in Go felt very natural, and»

## YouTube: la cita en python.org/about/quotes

https://www.python.org/about/quotes/

- «Python is fast enough for our site and allows us to produce maintainable features in record times, with a minimum of developers," said Cuong Do, Software Architect, YouTube.com . Industrial Light & Magic "Python plays a key role in our production pipeline. Without it a project the size of Star Wars:»

## Instagram: Django, mil millones de usuarios (PyCon US 2019, «Python @Scale: An Instagram Story»)

https://pycon-archive.python.org/2019/schedule/presentation/372

- «Instagram employs Python in one of the world's largest settings, using it to serve 1 billion monthly active users. We chose Python because of its reputation for simplicity and practicality, which aligns well with our philosophy of “do the simple thing first.” Come learn about the challenges, learnin»
- «We chose Python because of its reputation for simplicity and practicality, which aligns well with our philosophy of “do the simple thing first.” Come learn about the challenges, learnings, and techniques used at Instagram to maintain and advance our million-LOC, thousand endpoint Django application.»
- «thousand endpoint Django application. We will discuss how we empower engineers to build quickly while managing complexity and maintaining a high-quality codebase. Topics may include AST-based lint frameworks, tools for large-scale codebase refactors, adopting Python type annotations, types for Djang»

## NASA JPL: F´ voló en Ingenuity (fprime.jpl.nasa.gov/overview/projects)

https://fprime.jpl.nasa.gov/overview/projects/

- «Mars Helicopter (Ingenuity) Type: Airborne NASA Center / Company: NASA JPL OS: Linux HW Platform: Qualcomm’s Snapdragon 801 Start Date: Jul. 30, 2020 End Date: Ongoing Target: Mars Image Credit: NASA/JPL-Caltech Learn More Lunar Flashlight CubeSat Type: Technology Demonstration, CubeSat/SmallSat NAS»

## Go: última versión (go.dev/dl/?mode=json)

- estables: go1.27.5, go1.26.12

## Repositorios (gh api)

- google/grumpy · Grumpy is a Python to Go source code transcompiler and runtime. · lenguaje Go · creado 2016-12-21 · archivado true · Go 77.1 %, Python 21.8 %, Makefile 1.1 %
- facebookincubator/cinderx · High-performance Python runtime extensions · lenguaje C++ · creado 2024-06-03 · archivado false · C++ 39.6 %, Python 32.5 %, C 27.5 %, Shell 0.2 %
- nasa/fprime · F´ - A flight software and embedded systems framework · lenguaje C++ · creado 2017-06-22 · archivado false · C++ 85.1 %, FPP 6.3 %, CMake 4.7 %, Python 2.2 %
- nasa/fprime-gds · F´ Python Ground Data System (GDS). · lenguaje Python · creado 2021-05-28 · archivado false · Python 52.9 %, JavaScript 39.3 %, CSS 6.9 %, HTML 1.0 %
- spacetelescope/jwst · processing pipeline for James Webb Space Telescope imagery and spectroscopy · lenguaje Python · creado 2016-06-06 · archivado false · Python 98.3 %, C 1.7 %
- cinderx README: «hon extension that improves the performance of the Python runtime. ## Status CinderX is under active development. It is used in production at Meta for use-cases like the Instagram Django service. It is **experimental** for external users. New releases are published to PyPI on a w»
- fprime README: «A C++ framework that provides core capabilities such as message queues and threads - Modeling tools for specifying compo» · «Python 3.10+](https://www.python.org/dow»
