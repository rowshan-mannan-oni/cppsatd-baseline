"""Dataset loading, cleaning, and context assembly.

Owner: Rowshan (schema, cleaning) / Hamim (context assembly). Week 0.

Contract this module must satisfy before G0:
  - load_manual(path)          -> DataFrame of the 35,098 manually annotated rows
  - load_all_comments(path)    -> DataFrame of the 531,367 mined comments
  - normalise_comment(text)    -> lowercased, whitespace-collapsed, comment markers
                                  stripped; used by the dedup analysis AND by
                                  splits.py, so both must call the same function
  - assemble(row, context)     -> model input string for one of the context
                                  conditions below, truncated to 512 tokens

Context conditions (00_GLOBAL_PLAN.md §4):
  C0  comment only
  C1  comment + 1 line preceding + 1 line succeeding
  C2  comment + 4 + 4
  C3  comment + 16 + 16
  C4  comment + full preceding + full succeeding
  C2p comment + 4 lines preceding only    <- directional probe (contribution C3)
  C2s comment + 4 lines succeeding only   <- directional probe (contribution C3)
"""

CONTEXT_CONDITIONS = ("C0", "C1", "C2", "C3", "C4", "C2p", "C2s")

# Five-class labels as CppSATD ships them. Design/Code is a single merged class.
SATD_CLASSES = ("Design/Code", "Requirement", "Defect", "Test", "Documentation")

PROJECTS = ("TensorFlow", "ReactNative", "Godot", "Bitcoin", "Swift")


def load_manual(path):
    raise NotImplementedError


def load_all_comments(path):
    raise NotImplementedError


def normalise_comment(text):
    raise NotImplementedError


def assemble(row, context):
    raise NotImplementedError
