%global tf_version        2.19.0
%global absl_commit       987c57f325f7fa8472fa84e1f885f7534d391b0d
%global eigen_commit      dcbaf2d608f306450f1e74949eb87e9a22a7ef4b
%global farmhash_commit   0d859a811870d10f53a594927d0d0b97573ad06d
%global gemmlowp_commit   16e8662c34917be0065110bfcd9cc27d30f52fdf
%global ml_dtypes_commit  00d98cd92ade342fef589c0470379abb27baebe9
%global cpuinfo_commit    8a9210069b5a37dd89ed118a783945502a30a4ae
%global ruy_commit        3286a34cc8de6149ac6844107dfdffac91531e72
%global xnnpack_commit    1b918df9d1744ae40725254f4baa592ed05c912e

Name:           tensorflow-lite
Version:        2.0.2a1
Release:        0
Summary:        TensorFlow Lite runtime from the LiteRT project
License:        Apache-2.0
URL:            https://github.com/google-ai-edge/LiteRT
Source0:        https://github.com/google-ai-edge/LiteRT/archive/refs/tags/v%{version}.tar.gz#/LiteRT-%{version}.tar.gz
Source1:        https://github.com/tensorflow/tensorflow/archive/refs/tags/v%{tf_version}.tar.gz#/tensorflow-%{tf_version}.tar.gz
# Dependency snapshots consumed by the CMake build (no network at build time).
Source10:       https://github.com/abseil/abseil-cpp/archive/%{absl_commit}.tar.gz#/abseil-cpp-%{absl_commit}.tar.gz
Source11:       https://gitlab.com/libeigen/eigen/-/archive/%{eigen_commit}/eigen-%{eigen_commit}.tar.gz
Source12:       https://github.com/google/farmhash/archive/%{farmhash_commit}.tar.gz#/farmhash-%{farmhash_commit}.tar.gz
Source13:       https://storage.googleapis.com/mirror.tensorflow.org/github.com/petewarden/OouraFFT/archive/v1.0.tar.gz#/fft2d-v1.0.tar.gz
Source14:       https://github.com/google/flatbuffers/archive/refs/tags/v25.9.23.tar.gz#/flatbuffers-v25.9.23.tar.gz
Source15:       https://github.com/google/gemmlowp/archive/%{gemmlowp_commit}.tar.gz#/gemmlowp-%{gemmlowp_commit}.tar.gz
Source16:       https://github.com/jax-ml/ml_dtypes/archive/%{ml_dtypes_commit}.tar.gz#/ml_dtypes-%{ml_dtypes_commit}.tar.gz
Source17:       https://storage.googleapis.com/mirror.tensorflow.org/github.com/intel/ARM_NEON_2_x86_SSE/archive/a15b489e1222b2087007546b4912e21293ea86ff.tar.gz#/neon2sse-a15b489e.tar.gz
Source18:       https://github.com/pytorch/cpuinfo/archive/%{cpuinfo_commit}.tar.gz#/cpuinfo-%{cpuinfo_commit}.tar.gz
Source19:       https://github.com/google/ruy/archive/%{ruy_commit}.tar.gz#/ruy-%{ruy_commit}.tar.gz
Source20:       https://github.com/google/XNNPACK/archive/%{xnnpack_commit}.tar.gz#/XNNPACK-%{xnnpack_commit}.tar.gz
Source21:       https://github.com/google/pthreadpool/archive/0e6ca13779b57d397a5ba6bfdcaa8a275bc8ea2e.zip#/pthreadpool-0e6ca137.zip
Source22:       https://github.com/Maratyszcza/FP16/archive/0a92994d729ff76a58f692d3028ca1b64b145d91.zip#/FP16-0a92994d.zip

BuildRequires:  cmake >= 3.20
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  unzip
BuildRequires:  zlib-devel

%description
TensorFlow Lite (LiteRT v1 compatibility layer) provides a compact, high
performance inference runtime for edge and embedded platforms. This package
builds the upstream LiteRT sources into the shared libtensorflow-lite runtime
without relying on network downloads during the build; every third-party
snapshot consumed by the CMake project is provided explicitly as an RPM
Source and referenced locally.

%package        devel
Summary:        Development files for %{name}
Requires:       %{name} = %{version}-%{release}

%description    devel
Headers, CMake configuration files, and the unversioned linker symlink needed
to build software against libtensorflow-lite.

%prep
%setup -q -n LiteRT-%{version}

# Unpack the TensorFlow snapshot that provides shared sources referenced by
# LiteRT's CMake build.
tar -xf %{SOURCE1} -C %{_builddir}

# Provide offline copies of dependencies that LiteRT would otherwise fetch.
mkdir -p %{_builddir}/third_party
pushd %{_builddir}/third_party
unzip -q %{SOURCE21}
rm -rf pthreadpool && mv pthreadpool-0e6ca13779b57d397a5ba6bfdcaa8a275bc8ea2e pthreadpool
unzip -q %{SOURCE22}
rm -rf fp16 && mv FP16-0a92994d729ff76a58f692d3028ca1b64b145d91 fp16
popd

%build
%cmake \
  -DBUILD_SHARED_LIBS=ON \
  -DTENSORFLOW_SOURCE_DIR=%{_builddir}/tensorflow-%{tf_version} \
  -DTFLITE_ENABLE_INSTALL=ON \
  -DTFLITE_ENABLE_BENCHMARK_MODEL=OFF \
  -DTFLITE_ENABLE_LABEL_IMAGE=OFF \
  -DTFLITE_ENABLE_PYTHON=OFF \
  -DPTHREADPOOL_SOURCE_DIR=%{_builddir}/third_party/pthreadpool \
  -DFP16_SOURCE_DIR=%{_builddir}/third_party/fp16 \
  -DOVERRIDABLE_FETCH_CONTENT_abseil-cpp_URL=file://%{SOURCE10} \
  -DOVERRIDABLE_FETCH_CONTENT_eigen_URL=file://%{SOURCE11} \
  -DOVERRIDABLE_FETCH_CONTENT_farmhash_URL=file://%{SOURCE12} \
  -DOVERRIDABLE_FETCH_CONTENT_fft2d_URL=file://%{SOURCE13} \
  -DOVERRIDABLE_FETCH_CONTENT_flatbuffers_URL=file://%{SOURCE14} \
  -DOVERRIDABLE_FETCH_CONTENT_gemmlowp_URL=file://%{SOURCE15} \
  -DOVERRIDABLE_FETCH_CONTENT_ml_dtypes_URL=file://%{SOURCE16} \
  -DOVERRIDABLE_FETCH_CONTENT_neon2sse_URL=file://%{SOURCE17} \
  -DOVERRIDABLE_FETCH_CONTENT_cpuinfo_URL=file://%{SOURCE18} \
  -DOVERRIDABLE_FETCH_CONTENT_ruy_URL=file://%{SOURCE19} \
  -DOVERRIDABLE_FETCH_CONTENT_xnnpack_URL=file://%{SOURCE20}
%cmake_build

%install
%cmake_install

%files
%license LICENSE
%{_libdir}/libtensorflow-lite.so.*

%files devel
%dir %{_includedir}/tensorflow
%{_includedir}/tensorflow/lite
%{_libdir}/libtensorflow-lite.so
%{_libdir}/cmake/tensorflow-lite/
*** End of File