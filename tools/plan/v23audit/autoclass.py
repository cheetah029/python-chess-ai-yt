"""Rule-based first pass of the registry (#648): only items whose role makes them structural
without judgement. Everything else is left for item-by-item review. Rules, each with its reason:
- None anywhere: an absence marker ("not given", "no value"), not a setting;
- a bool returned or assigned as a predicate result, or compared: a truth value, not a switch
  (bools that are DEFAULTS or module constants are switches and are reviewed);
- 0 compared (emptiness or sign), 0-3 or -1 as a subscript (a position in a term), 1 added/subtracted or +=: indexing,
  counting and emptiness, not a threshold;
- a string that is a GDL keyword or a relation/term name read from the description's syntax
  (the KEYWORDS list), or a dictionary key / attribute-like key used to look up a record field,
  or text of an error message: a name, not a setting.
Numbers that compare against a size, count or weight are never structural here (user rule).
"""
import ast

GDL = {'role', 'init', 'true', 'next', 'legal', 'does', 'goal', 'terminal', 'distinct', 'not', 'or', 'and',
       'sees', 'random', 'base', 'input', '<=', 'knows'}


def classify(item):
    v = item['value']
    role = item['role']
    kind = item['kind']
    if kind in ('order', 'random'):
        return None
    val = ast.literal_eval(v)
    if val is None:
        return ('structural', 'None is an absence marker, not a setting')
    if isinstance(val, bool) and kind == 'literal' and (role in ('return', 'assign', 'compare')
                                                        or role.startswith('call:') or role == 'other'):
        return ('structural', 'a truth value computed by the code, not a switch')
    if isinstance(val, int) and not isinstance(val, bool):
        if val == 0 and role == 'compare':
            return ('structural', 'emptiness or sign test')
        if val in (0, 1, 2, 3, -1) and role == 'subscript':
            return ('structural', 'an index into a GDL term or list (a position, e.g. the move of does(R, M))')
        if val == 1 and (role in ('binop:Add', 'binop:Sub', 'augassign')):
            return ('structural', 'counting or stepping by one')
        if val == 0 and role in ('assign', 'return') and kind == 'literal':
            return ('structural', 'a counter or total starting at zero')
    if isinstance(val, str):
        if role == 'message' or role == 'assert':
            return ('structural', 'text of an error or check message')
        if val in GDL:
            return ('structural', 'a GDL keyword: part of the language, not a setting')
        if role in ('dictkey', 'subscript') or role.startswith('call:get') or role.startswith('call:setdefault'):
            return ('structural', 'a record field name used as a key')
        if val in ('', ' ', ',', '\n', '(', ')', '_', '?', '.', ':', '-', '|'):
            return ('structural', 'punctuation used in building or reading text')
    return None
