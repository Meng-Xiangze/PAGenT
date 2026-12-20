"""The evidence queue and offline tools can be used without importing the agent loop."""
__version__ = '0.8.1'
__all__ = ['ask']


def __getattr__(name):
    if name == 'ask':
        from .session import ask
        return ask
    raise AttributeError(name)
