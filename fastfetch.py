"""System information tool; uses only Python's standard library."""
import ctypes
import getpass
import os
import platform
import shutil
import socket
import sys
from datetime import datetime

GB = 1024 ** 3


def section(title):
    print("\n--- " + title + " " + "-" * max(0, 38 - len(title)))


def info(label, value):
    print(f"{label:<22} {value}")


def bar(used, total):
    fraction = used / total if total else 0
    blocks = min(20, max(0, int(fraction * 20)))
    return f"[{'#' * blocks}{'-' * (20 - blocks)}] {fraction:.0%}"


def show_memory():
    if os.name != "nt":
        info("RAM and uptime:", "Windows only in this version")
        return

    class MemoryStatus(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in (
                "total", "available", "page_total", "page_available",
                "virtual_total", "virtual_available", "extended_available"
            )
        ]

    memory = MemoryStatus()
    memory.length = ctypes.sizeof(memory)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(memory)):
        info("RAM total:", f"{memory.total / GB:.1f} GiB")
        info("RAM available:", f"{memory.available / GB:.1f} GiB")
        info("RAM usage:", bar(memory.total - memory.available, memory.total))
    else:
        info("RAM:", "Unavailable")
    uptime = ctypes.windll.kernel32.GetTickCount64
    uptime.restype = ctypes.c_ulonglong
    days, remaining = divmod(uptime() // 60000, 1440)
    hours, minutes = divmod(remaining, 60)
    info("Windows uptime:", f"{days}d {hours}h {minutes}m")


def show_storage():
    paths = [os.path.abspath(os.sep)]
    if os.name == "nt":
        mask = ctypes.windll.kernel32.GetLogicalDrives()
        paths = [f"{chr(65 + i)}:\\" for i in range(26) if mask & (1 << i)]
        paths = [p for p in paths if ctypes.windll.kernel32.GetDriveTypeW(p) == 3]
    for path in paths:
        try:
            disk = shutil.disk_usage(path)
            info("Drive:", path)
            info("Total / free:", f"{disk.total / GB:.1f} / {disk.free / GB:.1f} GiB")
            info("Used:", bar(disk.used, disk.total))
        except OSError:
            info("Drive:", path + " (unavailable)")


def main():
    now = datetime.now().astimezone()
    terminal = shutil.get_terminal_size()
    print("=" * 50)
    print("                 PYTHON FETCH")
    print("=" * 50)
    section("SYSTEM")
    info("User:", getpass.getuser())
    info("Computer:", socket.gethostname())
    info("Operating system:", f"{platform.system()} {platform.release()}")
    info("OS version:", platform.version())
    info("Architecture:", platform.machine())
    info("Processor:", platform.processor() or "Unknown")
    info("Logical CPU threads:", os.cpu_count() or "Unknown")
    section("MEMORY AND UPTIME")
    show_memory()
    section("STORAGE")
    show_storage()
    section("NETWORK")
    try:
        addresses = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)
        info("Local IPv4:", ", ".join(sorted({entry[4][0] for entry in addresses})))
    except OSError:
        info("Local IPv4:", "Unavailable")
    section("PYTHON AND ENVIRONMENT")
    info("Python version:", platform.python_version())
    info("Implementation:", platform.python_implementation())
    info("Python bitness:", f"{ctypes.sizeof(ctypes.c_void_p) * 8}-bit")
    info("Executable:", sys.executable)
    info("Working folder:", os.getcwd())
    info("Script folder:", os.path.dirname(os.path.abspath(__file__)))
    info("Terminal size:", f"{terminal.columns} columns x {terminal.lines} rows")
    info("Shell:", os.environ.get("COMSPEC") or os.environ.get("SHELL", "Unknown"))
    section("DATE AND TIME")
    info("Local time:", now.strftime("%Y-%m-%d %H:%M:%S"))
    info("Timezone:", now.tzname())
    info("UTC offset:", now.strftime("%z"))
    print("\n" + "=" * 50)


if __name__ == "__main__":
    main()
