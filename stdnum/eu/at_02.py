# at_02.py - functions for handling AT-02 (SEPA Creditor identifier)
#
# Copyright (C) 2014-2016 Sergi Almacellas Abellana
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

"""SEPA Identifier of the Creditor (AT-02).

This identifier is indicated in the ISO 20022 data element `Creditor Scheme
Identification`. The creditor can be a legal entity, or an association that
is not a legal entity, or a person.

The first two digits contain the ISO country code, the next two are check
digits for the ISO 7064 Mod 97, 10 checksum, the next tree contain the
Creditor Business Code (or `ZZZ` if no business code used) and the remainder
contains the country-specific identifier.

>>> validate('ES 23 ZZZ 47690558N')
'ES23ZZZ47690558N'
>>> validate('ES2300047690558N')
'ES2300047690558N'
>>> compact('ES++()+23ZZZ4//7690558N')
'ES23ZZZ47690558N'
>>> compact('mt50zzz670169305t') # EPC262-08 Version 12.0 / 8.1.15 Malta, example identifier, lowercased
'MT50ZZZ670169305T'
>>> calc_check_digits('ESXXZZZ47690558N')
'23'
>>> validate('ES23!!!47690558N')
Traceback (most recent call last):
    ...
InvalidFormat: The number has an invalid format.
>>> validate('ESBYZZZ47690558N')
Traceback (most recent call last):
    ...
InvalidFormat: The number has an invalid format.
"""

from __future__ import annotations

import re

from stdnum.exceptions import *
from stdnum.iso7064 import mod_97_10
from stdnum.util import clean


def compact(number: str) -> str:
    """Convert the AT-02 number to the minimal representation. This strips
    the number of any valid separators and removes invalid characters."""
    return clean(number, ' -/?:().,\'+"').upper()


def validate(number: str) -> str:
    """Check if the number provided is a valid AT-02."""
    number = compact(number)
    # The country code is two letters, followed by two check digits and
    # the three character alphanumeric Creditor Business Code. The
    # business code is not part of the checksum so check its format here.
    if not re.match(r'^[A-Z]{2}[0-9]{2}[A-Z0-9]{3}', number):
        raise InvalidFormat()
    # Perform checksum validation, excluding positions 5 to 7 and moving
    # some digits to the end
    mod_97_10.validate(number[7:] + number[:4])
    return number


def is_valid(number: str) -> bool:
    """Check if the number provided is a valid AT-02."""
    try:
        return bool(validate(number))
    except ValidationError:
        return False


def calc_check_digits(number: str) -> str:
    """Calculate the check digits that should be put in the number to make it
    valid. Check digits in the supplied number are ignored."""
    number = compact(number)
    return mod_97_10.calc_check_digits(number[7:] + number[:2])
