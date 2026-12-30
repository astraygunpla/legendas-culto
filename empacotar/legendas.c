#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <windows.h>

int WINAPI wWinMain(HINSTANCE app, HINSTANCE prev, PWSTR args, int show) {
    wchar_t path[32768];
    if (!GetModuleFileNameW(NULL, path, 32768)) return 1;
    wchar_t *argv[] = {path, L"-I", L"-B", L"-X", L"utf8", L"-m", L"iniciar", L"--teste"};
    return Py_Main(wcscmp(args, L"--teste") == 0 ? 8 : 7, argv);
}
