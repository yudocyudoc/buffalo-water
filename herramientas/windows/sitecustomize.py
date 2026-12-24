"""Windows no tiene SIGALRM y varios programas lo usan como límite de tiempo. `reproducir.py` pone esta carpeta en PYTHONPATH para que
arranquen igual: ahí el límite simplemente no se aplica."""
import signal

if not hasattr(signal, "SIGALRM"):
    _original = signal.signal
    signal.SIGALRM, signal.alarm = 14, lambda segundos: 0
    signal.signal = lambda cual, que: None if cual == 14 else _original(cual, que)
