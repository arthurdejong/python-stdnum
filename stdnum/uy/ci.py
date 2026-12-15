# ci.py - functions for handling Uruguay CI numbers
# coding: utf-8
#
# Copyright (C) 2026 Bruno Cencio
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

"""CI (Cédula de Identidad, Uruguay personal identity number).

The Cédula de Identidad (CI), nowadays also called Documento de Identidad, is
the number of the mandatory identity document issued to every person living
in Uruguay by the Dirección Nacional de Identificación Civil (DNIC).

The number is assigned sequentially and is followed by a check digit
calculated with a weighted modulus 10 algorithm. It is usually written with
dots as thousands separators and a hyphen before the check digit, for
example 1.234.567-2. Older numbers have one digit less.

More information:

* https://en.wikipedia.org/wiki/Identity_Document_(Uruguay)
* https://www.impo.com.uy/bases/decretos/501-1978 (article 2)
* https://www.agesic.gub.uy/innovaportal/file/1634/1/modelo_de_datos.pdf (page 70)

>>> validate('1.234.567-2')
'12345672'
>>> validate('1.234.567-3')
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('123456789')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> format('12345672')
'1.234.567-2'
"""

from __future__ import annotations

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


def compact(number: str) -> str:
    """Convert the number to the minimal representation.

    This strips the number of any valid separators and removes surrounding
    whitespace.
    """
    return clean(number, ' .-')


def calc_check_digit(number: str) -> str:
    """Calculate the check digit for the number without the check digit.

    Numbers shorter than 7 digits are padded with zeros on the left.
    """
    weights = (2, 9, 8, 7, 6, 3, 4)
    total = sum(int(n) * w for w, n in zip(weights, number.zfill(7)))
    return str(-total % 10)


def validate(number: str) -> str:
    """Check if the number is a valid Uruguay CI number.

    This checks the length, formatting and check digit.
    """
    number = compact(number)
    if not isdigits(number):
        raise InvalidFormat()
    if len(number) not in (7, 8):
        raise InvalidLength()
    if number[-1] != calc_check_digit(number[:-1]):
        raise InvalidChecksum()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid Uruguay CI number."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def format(number: str) -> str:
    """Reformat the number to the standard presentation format."""
    number = compact(number)
    return '.'.join((number[:-7], number[-7:-4], number[-4:-1])).lstrip('.') + '-' + number[-1]
