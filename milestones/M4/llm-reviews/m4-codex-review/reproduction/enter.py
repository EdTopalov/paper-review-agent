"""Drop namespace capabilities across exec, then enter the read-only checkout."""
import ctypes
import os
import sys
libc = ctypes.CDLL(None, use_errno=True)
def prctl(option, arg):
    if libc.prctl(option, arg, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "prctl")
prctl(38, 1)
prctl(28, 3)  # SECBIT_NOROOT and its lock
for cap in range(int(open('/proc/sys/kernel/cap_last_cap').read())+1):
    prctl(24, cap)
os.chdir('/repo')
os.execvp(sys.argv[1], sys.argv[1:])
