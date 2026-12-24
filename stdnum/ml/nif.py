# nif.py - functions for handling Mali NIF numbers
# coding: utf-8
#
# Copyright (C) 2026 Niass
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

"""NIF (Numéro d'Identification Fiscale, Mali tax number).

The NIF is issued by the Direction Générale des Impôts (DGI) and identifies
natural and legal persons for tax purposes in Mali.

The number consists of 9 digits followed by a letter. The first four digits
identify the tax office (two digits for the region and two for the office
within that region), the next five digits are a sequence number. The letters
I, O, Q, S, U and Z are not used as last character.

The last letter appears to be a check letter but no description of the
algorithm was found, so it is not verified.

More information:

* https://www.dgi.gouv.ml/comment-obtenir-un-numero-didentification-fiscal-nif/
* https://www.dgi.gouv.ml/wp-content/uploads/2018/11/Livre_dor.pdf
* https://www.dgi.gouv.ml/nif/

>>> validate('087800040B')
'087800040B'
>>> validate('087800040O')  # the letter O is not used
Traceback (most recent call last):
    ...
InvalidFormat: ...
>>> validate('087800040')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> format('087800040 b')
'087800040B'
"""

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


# The letters that can be used as last character
_alphabet = 'ABCDEFGHJKLMNPRTVWXY'


def compact(number: str) -> str:
    """Convert the number to the minimal representation.

    This strips the number of any valid separators and removes surrounding
    whitespace.
    """
    return clean(number, ' -/.,').upper()


def validate(number: str) -> str:
    """Check if the number is a valid Mali NIF.

    This checks the length and formatting.
    """
    number = compact(number)
    if len(number) != 10:
        raise InvalidLength()
    if not isdigits(number[:-1]) or number[-1] not in _alphabet:
        raise InvalidFormat()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid Mali NIF."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def format(number: str) -> str:
    """Reformat the number to the standard presentation format."""
    return compact(number)
