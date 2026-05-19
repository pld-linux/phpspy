#
# Conditional build:
%bcond_with	zend	# build against Zend headers instead of bundled PHP structs
%bcond_with	tests	# run upstream tests (needs PHP CLI)
#
%define		termbox2_commit	915b186bdc94c6a79537dbe1e7479af2d26f5081

Summary:	Low-overhead sampling profiler for PHP
Summary(pl.UTF-8):	Próbkujący profiler PHP o niskim narzucie
Name:		phpspy
Version:	0.7.0
Release:	1
License:	MIT
Group:		Development/Tools
#Source0Download: https://github.com/adsr/phpspy/releases
Source0:	https://github.com/adsr/phpspy/archive/v%{version}/%{name}-%{version}.tar.gz
# Source0-md5:	082780c9f5e186d9e23cf87c6d8cdfb5
Source1:	https://github.com/termbox/termbox2/archive/%{termbox2_commit}/termbox2-%(echo %{termbox2_commit} | cut -c1-8).tar.gz
# Source1-md5:	f483831b8cf72aee8dcbb100e19f8a0c
Patch0:		%{name}-shebang.patch
Patch1:		%{name}-makefile.patch
URL:		https://github.com/adsr/phpspy
%{?with_zend:BuildRequires:	php-devel >= 3:7.0.0}
BuildRequires:	rpm-build >= 4.6
BuildRequires:	rpmbuild(macros) >= 1.605
%if %{with tests}
BuildRequires:	php-cli >= 3:7.0.0
%endif
Requires:	perl-base
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
phpspy is a low-overhead sampling profiler for PHP. It reads remote
process memory via process_vm_readv(2) and uses ptrace(2) only briefly
to attach, so the target PHP process keeps running with negligible
slowdown. Captured stack traces can be fed into Brendan Gregg's
FlameGraph or other downstream tooling.

%description -l pl.UTF-8
phpspy to próbkujący profiler PHP o niskim narzucie. Odczytuje pamięć
zdalnego procesu przez process_vm_readv(2) i używa ptrace(2) tylko
chwilowo do podłączenia się, dzięki czemu profilowany proces PHP
działa dalej z pomijalnym spowolnieniem. Zebrane ślady stosu można
podać do FlameGraph Brendana Gregga lub innych narzędzi.

%prep
%setup -q -a1
%{__rm} -r vendor/termbox2
%{__mv} termbox2-%{termbox2_commit} vendor/termbox2
%patch -P0 -p1
%patch -P1 -p1

%build
%{__make} \
	CC="%{__cc}" \
	CFLAGS="%{rpmcflags} %{rpmcppflags}" \
	LDFLAGS="%{rpmldflags}" \
	%{?with_zend:USE_ZEND=1}

%if %{with tests}
%{__make} test
%endif

%install
rm -rf $RPM_BUILD_ROOT
%{__make} install \
	DESTDIR=$RPM_BUILD_ROOT \
	prefix=%{_prefix}

install -p stackcollapse-phpspy.pl $RPM_BUILD_ROOT%{_bindir}/stackcollapse-phpspy.pl

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc LICENSE README.md
%attr(755,root,root) %{_bindir}/phpspy
%attr(755,root,root) %{_bindir}/stackcollapse-phpspy.pl
