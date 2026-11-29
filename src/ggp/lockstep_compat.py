"""Comparable state facts (shared by the lockstep check and its tests)."""

#: Fluents left out of a state comparison, with the reason.
NOT_COMPARED = {
    'turn_number': 'only turn_number(1) is read by any rule; the GDL '
                   'counter stops at 10, the converter writes the raw count',
}


def comparable(facts):
    return frozenset(f for f in facts
                     if not (isinstance(f, tuple) and f
                             and f[0] in NOT_COMPARED))
