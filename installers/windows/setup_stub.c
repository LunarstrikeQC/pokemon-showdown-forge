/* Pokemon Showdown Forge - Windows Setup stub (home-made, MIT).
 *
 * A real double-click Setup.exe: the portable payload ZIP is appended to
 * this executable with a footer (magic + offset + size). On run it:
 *   1. extracts the payload to %LOCALAPPDATA%\Programs\Showdown Toolkit
 *      (folder name kept from the former Showdown Toolkit so an
 *      existing data\\usernames.txt and settings are preserved)
 *      using the tar.exe shipped with Windows 10 1803+ / Windows 11,
 *   2. creates Desktop + Start Menu launchers,
 *   3. offers to launch the app.
 * No admin rights, no Python/Node to install: runtimes are embedded in
 * the payload. An existing data\usernames.txt is preserved on upgrade.
 */
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>

static const char MAGIC[9] = "STKSETP1"; /* 8 chars + NUL in footer */

static int mkdirs(const char *path) {
    char buf[MAX_PATH * 2];
    strncpy(buf, path, sizeof(buf) - 1); buf[sizeof(buf) - 1] = 0;
    for (char *p = buf + 3; *p; p++) {
        if (*p == '\\') { *p = 0; CreateDirectoryA(buf, NULL); *p = '\\'; }
    }
    CreateDirectoryA(buf, NULL);
    return GetFileAttributesA(buf) != INVALID_FILE_ATTRIBUTES;
}

static int write_file(const char *path, const char *data, DWORD len) {
    HANDLE h = CreateFileA(path, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS,
                           FILE_ATTRIBUTE_NORMAL, NULL);
    if (h == INVALID_HANDLE_VALUE) return 0;
    DWORD done = 0; int ok = WriteFile(h, data, len, &done, NULL) && done == len;
    CloseHandle(h); return ok;
}

static int run_wait(char *cmd) {
    STARTUPINFOA si = { sizeof(si) }; PROCESS_INFORMATION pi;
    si.dwFlags = STARTF_USESHOWWINDOW; si.wShowWindow = SW_HIDE;
    if (!CreateProcessA(NULL, cmd, NULL, NULL, FALSE, CREATE_NO_WINDOW,
                        NULL, NULL, &si, &pi)) return -1;
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 1; GetExitCodeProcess(pi.hProcess, &code);
    CloseHandle(pi.hProcess); CloseHandle(pi.hThread);
    return (int)code;
}

int WINAPI WinMain(HINSTANCE inst, HINSTANCE prev, LPSTR args, int show) {
    (void)inst; (void)prev; (void)args; (void)show;
    char self[MAX_PATH], local[MAX_PATH], dest[MAX_PATH * 2];
    GetModuleFileNameA(NULL, self, MAX_PATH);
    if (!GetEnvironmentVariableA("LOCALAPPDATA", local, MAX_PATH)) {
        MessageBoxA(NULL, "LOCALAPPDATA not found.", "Pokemon Showdown Forge Setup", MB_ICONERROR);
        return 1;
    }
    snprintf(dest, sizeof(dest), "%s\\Programs\\Showdown Toolkit", local);

    /* Read footer: MAGIC(8) + payload_offset(u64) + payload_size(u64). */
    HANDLE h = CreateFileA(self, GENERIC_READ, FILE_SHARE_READ, NULL,
                           OPEN_EXISTING, 0, NULL);
    if (h == INVALID_HANDLE_VALUE) return 1;
    LARGE_INTEGER fsize; GetFileSizeEx(h, &fsize);
    char footer[24]; DWORD got = 0;
    LARGE_INTEGER pos; pos.QuadPart = fsize.QuadPart - 24;
    SetFilePointerEx(h, pos, NULL, FILE_BEGIN);
    ReadFile(h, footer, 24, &got, NULL);
    if (got != 24 || memcmp(footer, MAGIC, 8) != 0) {
        MessageBoxA(NULL, "Installer payload missing (corrupt download?).",
                    "Pokemon Showdown Forge Setup", MB_ICONERROR);
        CloseHandle(h); return 1;
    }
    uint64_t off, size;
    memcpy(&off, footer + 8, 8); memcpy(&size, footer + 16, 8);

    if (MessageBoxA(NULL,
            "Install Pokemon Showdown Forge?\n\n"
            "It installs for your user only (no admin), with Python and "
            "Node.js embedded - nothing else to download.\n\n"
            "Unofficial fan-made tool, not affiliated with Pokemon, Nintendo, "
            "Game Freak, Smogon or Pokemon Showdown.\n\n"
            "Your username list is preserved on upgrade.",
            "Pokemon Showdown Forge Setup", MB_OKCANCEL | MB_ICONINFORMATION) != IDOK) {
        CloseHandle(h); return 0;
    }

    /* Preserve existing usernames.txt across upgrades. */
    char users[MAX_PATH * 2], users_bak[MAX_PATH * 2];
    snprintf(users, sizeof(users), "%s\\data\\usernames.txt", dest);
    snprintf(users_bak, sizeof(users_bak), "%s\\usernames-backup.txt", dest);
    CopyFileA(users, users_bak, FALSE);

    /* Write payload ZIP to temp, extract with Windows tar.exe. */
    char temp[MAX_PATH], payload[MAX_PATH * 2];
    GetTempPathA(MAX_PATH, temp);
    snprintf(payload, sizeof(payload), "%spokemon-showdown-forge-payload.zip", temp);
    HANDLE out = CreateFileA(payload, GENERIC_WRITE, 0, NULL, CREATE_ALWAYS,
                             FILE_ATTRIBUTE_TEMPORARY, NULL);
    if (out == INVALID_HANDLE_VALUE) { CloseHandle(h); return 1; }
    pos.QuadPart = (LONGLONG)off; SetFilePointerEx(h, pos, NULL, FILE_BEGIN);
    char chunk[65536]; uint64_t left = size; int ok = 1;
    while (left > 0) {
        DWORD want = left > sizeof(chunk) ? sizeof(chunk) : (DWORD)left;
        if (!ReadFile(h, chunk, want, &got, NULL) || got == 0) { ok = 0; break; }
        DWORD done = 0;
        if (!WriteFile(out, chunk, got, &done, NULL) || done != got) { ok = 0; break; }
        left -= got;
    }
    CloseHandle(h); CloseHandle(out);
    if (!ok || !mkdirs(dest)) {
        MessageBoxA(NULL, "Could not write the installer payload.",
                    "Pokemon Showdown Forge Setup", MB_ICONERROR);
        return 1;
    }
    char cmd[MAX_PATH * 4];
    snprintf(cmd, sizeof(cmd),
             "cmd.exe /c tar.exe -xf \"%s\" -C \"%s\" --strip-components=1",
             payload, dest);
    int rc = run_wait(cmd);
    DeleteFileA(payload);
    if (rc != 0) {
        MessageBoxA(NULL,
            "Extraction failed. Windows 10 (1803+) or Windows 11 is required "
            "(built-in tar.exe).", "Pokemon Showdown Forge Setup", MB_ICONERROR);
        return 1;
    }
    /* Restore preserved username list if the payload shipped an empty one. */
    char data_dir[MAX_PATH * 2];
    snprintf(data_dir, sizeof(data_dir), "%s\\data", dest); mkdirs(data_dir);
    WIN32_FILE_ATTRIBUTE_DATA bak;
    if (GetFileAttributesExA(users_bak, GetFileExInfoStandard, &bak) &&
        bak.nFileSizeLow > 0)
        CopyFileA(users_bak, users, FALSE);
    DeleteFileA(users_bak);

    /* Desktop + Start Menu launchers (.bat, no admin, no registry). */
    char bat[1024];
    snprintf(bat, sizeof(bat),
             "@echo off\r\ncd /d \"%s\\src\"\r\n"
             "start \"\" \"%s\\runtime\\python\\pythonw.exe\" "
             "showdown_registry_app.py\r\n", dest, dest);
    char profile[MAX_PATH], link[MAX_PATH * 2];
    if (GetEnvironmentVariableA("USERPROFILE", profile, MAX_PATH)) {
        snprintf(link, sizeof(link), "%s\\Desktop\\Pokemon Showdown Forge.bat", profile);
        write_file(link, bat, (DWORD)strlen(bat));
    }
    char appdata[MAX_PATH];
    if (GetEnvironmentVariableA("APPDATA", appdata, MAX_PATH)) {
        char menu[MAX_PATH * 2];
        snprintf(menu, sizeof(menu),
                 "%s\\Microsoft\\Windows\\Start Menu\\Programs", appdata);
        mkdirs(menu);
        snprintf(link, sizeof(link), "%s\\Pokemon Showdown Forge.bat", menu);
        write_file(link, bat, (DWORD)strlen(bat));
    }

    if (MessageBoxA(NULL, "Pokemon Showdown Forge installed.\n\nLaunch it now?",
                    "Pokemon Showdown Forge Setup",
                    MB_YESNO | MB_ICONINFORMATION) == IDYES) {
        char launch[MAX_PATH * 4];
        snprintf(launch, sizeof(launch),
                 "cmd.exe /c start \"\" \"%s\\runtime\\python\\pythonw.exe\" "
                 "\"%s\\src\\showdown_registry_app.py\"", dest, dest);
        run_wait(launch);
    }
    return 0;
}
