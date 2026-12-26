"""German starter words: Italian (German words need no German translation), written in four parts _de_1…_de_4
as `word|Italian` and turned here into the usual `word|German|Italian` lines."""

from ..seed_idioms import IT as _5
from ._de_1 import IT as _1
from ._de_2 import IT as _2
from ._de_3 import IT as _3
from ._de_4 import IT as _4

TEXT = "\n".join(
    "{}|-|{}".format(*line.split("|", 1)) for part in (_1, _2, _3, _4, _5) for line in part.splitlines() if line.strip()
)
