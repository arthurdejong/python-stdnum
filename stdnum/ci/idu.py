# idu.py - functions for handling Ivory Coast IDU numbers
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

"""IDU (Numéro d'Identifiant Unique, Ivory Coast company number).

The IDU is issued by the Centre de Promotion des Investissements en Côte
d'Ivoire (CEPICI) and identifies companies in Ivory Coast. It is distinct from
the tax number (NCC, Numéro de Compte Contribuable).

The number consists of the country code CI, a year (4 digits), a sequence
number (7 digits) and a letter.

The last letter is a check letter. It is described as using "modulo 26
according to the Luhn formula" but no variant of that was found that matches
published numbers, so it is not verified.

More information:

* https://www.idu.ci/
* https://annuaireidu.ci/
* https://abidjanmag.com/business-quest-ce-que-le-numero-didentifiant-unique-idu/

>>> validate('CI-2021-0002364 O')
'CI20210002364O'
>>> validate('CI-2021-0002364')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> validate('SN-2021-0002364 O')
Traceback (most recent call last):
    ...
InvalidComponent: ...
>>> format('CI20210002364O')
'CI-2021-0002364 O'
"""

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


def compact(number: str) -> str:
    """Convert the number to the minimal representation.

    This strips the number of any valid separators and removes surrounding
    whitespace.
    """
    return clean(number, ' -').upper()


def validate(number: str) -> str:
    """Check if the number is a valid Ivory Coast IDU.

    This checks the length and formatting.
    """
    number = compact(number)
    if len(number) != 14:
        raise InvalidLength()
    if not isdigits(number[2:-1]) or number[-1] not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        raise InvalidFormat()
    if number[:2] != 'CI':
        raise InvalidComponent()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid Ivory Coast IDU."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def format(number: str) -> str:
    """Reformat the number to the standard presentation format."""
    number = compact(number)
    return f'{number[:2]}-{number[2:6]}-{number[6:-1]} {number[-1]}'
