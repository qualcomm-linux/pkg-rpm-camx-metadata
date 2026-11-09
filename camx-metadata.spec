%global upstream_name camx-metadata
%global _hardened_build 1

Name:           camx-metadata
Version:        1.0.0
Release:        1%{?dist}
Summary:        Qualcomm Linux camera metadata management library

License:        BSD-3-Clause-Clear
URL:            https://github.com/qualcomm-linux/camx-metadata
Source0:        https://qartifactory-edge.qualcomm.com/artifactory/qsc_releases/software/chip/component/camx.qclinux.0.0/%{upstream_tag}/prebuilt_rpm/%{name}-%{version}_%{payload_release}.%{payload_distro}.aarch64.tar.gz

ExclusiveArch:  aarch64

BuildRequires:  gcc-c++
BuildRequires:  cmake >= 3.16
BuildRequires:  make
BuildRequires:  pkgconfig
BuildRequires:  systemd-rpm-macros

%description
The camx-metadata is a camera metadata management library that provides a
structured interface for handling camera-related metadata in embedded systems.
CAMX Metadata is a C library that implements a robust metadata packet system
for camera applications. It's based on the Android Open Source Project's
camera metadata framework.

%package        -n libcamx-metadata
Summary:        Qualcomm Linux camera metadata library - runtime

%description    -n libcamx-metadata
The camx-metadata is a camera metadata management library that provides a
structured interface for handling camera-related metadata in embedded systems.
This package contains the shared runtime library (libcamx_metadata).

%package        -n libcamx-metadata-devel
Summary:        Qualcomm Linux camera metadata library - development files
Requires:       libcamx-metadata%{?_isa} = %{version}-%{release}

%description    -n libcamx-metadata-devel
The camx-metadata is a camera metadata management library that provides a
structured interface for handling camera-related metadata in embedded systems.
This package contains the public headers, the pkg-config files and the
unversioned shared-library development symlinks needed to build software
against camx-metadata.

%prep
%autosetup -n %{upstream_name}-%{version}

%build
%cmake \
    -DCMAKE_INSTALL_SYSCONFDIR:PATH=%{_sysconfdir} \
    -DCMAKE_INSTALL_LIBEXECDIR:PATH=%{_libexecdir}

%cmake_build

%install
%cmake_install

%check
# The upstream test suites require camera hardware.

%files -n libcamx-metadata
%license LICENSE.txt
%{_libdir}/libcamx_metadata.so.*

%files -n libcamx-metadata-devel
%license LICENSE.txt
%doc README.md
%{_includedir}/system/
%{_libdir}/libcamx_metadata.so
%{_libdir}/pkgconfig/camx_metadata.pc

%changelog
* Mon Jun 29 2026 Maintainer <maintainer@example.com> - 1.0.0-1
- Initial RPM packaging for CentOS Stream 10 (aarch64)
