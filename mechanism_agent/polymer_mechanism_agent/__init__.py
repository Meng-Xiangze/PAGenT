"""The evidence queue and offline tools can be used without importing the agent loop."""
__all__ = ['ask']


def __getattr__(name):
    if name == 'ask':
        from .session import ask
        return ask
    raise AttributeError(name)
