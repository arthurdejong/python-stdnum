# kodemelli.py - functions for handling Iranian national identity codes
# coding: utf-8
#
# Copyright (C) 2026 Abolfazl Ranjbaran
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

"""Kod-e Melli (کد ملی, Iranian national identity code).

The national identity code is assigned by the National Organization for Civil
Registration to every Iranian citizen. It appears on the national identity
card and on the birth certificate.

The number consists of 10 digits: a three-digit code of the county where it
was issued, a six-digit serial number and a check digit. It is usually
written as XXX-XXXXXX-X. Leading zeros are part of the number.

More information:

* https://en.wikipedia.org/wiki/National_identification_number#Iran
* https://irangaah.ir/what/general/national-id-code-structure

>>> validate('001-301713-6')
'0013017136'
>>> validate('۰۰۱۳۰۱۷۱۳۶')
'0013017136'
>>> validate('0013017137')
Traceback (most recent call last):
    ...
InvalidChecksum: ...
>>> validate('001301713')
Traceback (most recent call last):
    ...
InvalidLength: ...
>>> validate('0010000003')  # the serial number cannot be zero
Traceback (most recent call last):
    ...
InvalidComponent: ...
>>> format('0013017136')
'001-301713-6'
"""

from __future__ import annotations

from stdnum.exceptions import *
from stdnum.util import clean, isdigits


_PERSIAN_DIGITS = str.maketrans(
    # Persian (extended Arabic-Indic) digits
    '۰۱۲۳۴۵۶۷۸۹'
    # Arabic-Indic digits
    '٠١٢٣٤٥٦٧٨٩',
    '0123456789' * 2)


def compact(number: str) -> str:
    """Convert the number to the minimal representation. This strips the
    number of any valid separators, removes surrounding whitespace and
    converts Persian and Arabic-Indic digits."""
    return clean(number, ' -.').strip().translate(_PERSIAN_DIGITS)


def calc_check_digit(number: str) -> str:
    """Calculate the check digit. The number passed should not have the
    check digit included."""
    check = sum((10 - i) * int(n) for i, n in enumerate(number)) % 11
    return str(check if check < 2 else 11 - check)


def validate(number: str) -> str:
    """Check if the number is a valid national identity code. This checks
    the length, formatting and check digit."""
    number = compact(number)
    if not isdigits(number):
        raise InvalidFormat()
    if len(number) != 10:
        raise InvalidLength()
    if number[3:9] == '000000':
        raise InvalidComponent()
    if len(set(number)) == 1:
        # a single repeated digit satisfies the checksum but is not a code
        raise InvalidFormat()
    if calc_check_digit(number[:-1]) != number[-1]:
        raise InvalidChecksum()
    return number


def is_valid(number: str) -> bool:
    """Check if the number is a valid national identity code."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def format(number: str) -> str:
    """Reformat the number to the standard presentation format."""
    number = compact(number)
    return '-'.join([number[:3], number[3:-1], number[-1:]])
