# orcid.py - functions for handling ORCID iDs
# coding: utf-8
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, see <https://www.gnu.org/licenses/>.

"""ORCID iD (Open Researcher and Contributor ID).

The ORCID iD is a persistent identifier for researchers and contributors. It
is an ISNI-compatible (ISO 27729) 16 character number where the last character
is a check digit calculated using ISO 7064 MOD 11-2 (an X represents 10).

ORCID says its iDs are typically assigned from blocks of the ISNI number
space that do not conflict with ISNIs assigned in other ways (for example
0000-0001-5000-0007 to 0000-0003-5000-0001 and 0009-0000-0000-0000 to
0009-0010-0000-0000). This module does not check those blocks: ORCID only
calls them typical, so it accepts any number that is a valid ISNI. Use it to
check the format and check digit, not to tell an ORCID iD from another ISNI.

The number is usually written with a hyphen every four characters and may be
preceded by the https://orcid.org/ prefix (http://orcid.org/ and orcid.org/
are also accepted).

This module only performs a local, structural validation (length and check
digit). It does not check that the iD is actually registered with ORCID.

More information:

* https://support.orcid.org/hc/en-us/articles/360006897674-Structure-of-the-ORCID-Identifier
* https://en.wikipedia.org/wiki/ORCID

>>> validate('0000-0002-1825-0097')
'0000000218250097'
>>> validate('https://orcid.org/0000-0002-1694-233X')
'000000021694233X'
>>> validate('0000-0002-1825-0098')  # invalid check digit
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('0000-0002-1825')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> format('000000021694233X')
'0000-0002-1694-233X'
"""

from __future__ import annotations

from stdnum import isni
from stdnum.exceptions import *
from stdnum.util import clean


_prefixes = ('https://orcid.org/', 'http://orcid.org/', 'orcid.org/')


def compact(number: str) -> str:
    """Convert the number to the minimal representation.

    This removes the https://orcid.org/ prefix (if any), strips the number of
    any valid separators and removes surrounding whitespace. Input that still
    contains a slash after that is returned as is (only stripped) so that it
    stays invalid.
    """
    original = clean(number).strip()
    number = original
    for prefix in _prefixes:
        if number.lower().startswith(prefix):
            number = number[len(prefix):]
            break
    if '/' in number:
        return original
    return clean(number, ' -').strip().upper()


def validate(number: str) -> str:
    """Check if the number is a valid ORCID iD.

    This checks the length, that the number consists of digits (and a
    possible X check digit) and the check digit. Spaces and hyphens are
    ignored wherever they appear. It does not check that the iD is registered.
    """
    number = compact(number)
    return isni.validate(number)


def is_valid(number: str) -> bool:
    """Check if the number is a valid ORCID iD (see :func:`validate`)."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def format(number: str) -> str:
    """Reformat the number with a hyphen every four characters."""
    number = compact(number)
    return '-'.join(number[i:i + 4] for i in range(0, len(number), 4))
