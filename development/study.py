"""Reproduce the training controls before evaluating the completed fixture."""
import preflight
import score


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    preflight.preflight()
    score.double_pass()
