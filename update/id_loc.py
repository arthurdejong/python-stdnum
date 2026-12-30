#!/usr/bin/env python3

# update/id_loc.py - script to download Indonisian location codes
#
# Copyright (C) 2026 Arthur de Jong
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

"""This script downloads the regions from https://github.com/cahyadsn/wilayah."""

import collections
import re

import requests


# The user agent that will be passed in requests
user_agent = 'Mozilla/5.0 (compatible; python-stdnum updater; +https://arthurdejong.org/python-stdnum/)'

# List of older codes that we want to retain but do not appear in the latest
# download
old_regencies = {
    '14.73': 'DUMAI',
    '64.04': 'KUTAI TIMUR',
    '64.05': 'BERAU',
    '64.06': 'MALINAU',
    '64.10': 'TANA TIDUNG',
    '64.73': 'TARAKAN',
    '73.25': 'LUWU TIMUR',
    '91.01': 'FAKFAK',
    '91.02': 'KAIMANA',
    '91.04': 'TELUK BINTUNI',
    '91.07': 'SORONG',
    '91.08': 'RAJA AMPAT',
    '91.09': 'TAMBRAUW',
    '94.09': 'BIAK NUMFOR',
    '94.10': 'PANIAI',
    '94.11': 'PUNCAK JAYA',
    '94.12': 'MIMIKA',
    '94.13': 'BOVEN DIGOEL',
    '94.14': 'MAPPI',
    '94.15': 'ASMAT',
    '94.16': 'YAHUKIMO',
    '94.17': 'PEGUNUNGAN BINTANG',
    '94.18': 'TOLIKARA',
    '94.19': 'SARMI',
    '94.20': 'KEEROM',
    '94.26': 'WAROPEN',
    '94.27': 'SUPIORI',
    '94.28': 'MAMBERAMO RAYA',
    '94.29': 'NDUGA',
    '94.30': 'LANNY JAYA',
    '94.31': 'MAMBERAMO TENGAH',
    '94.32': 'YALIMO',
    '94.33': 'PUNCAK',
    '94.34': 'DOGIYAI',
    '94.35': 'INTAN JAYA',
    '94.36': 'DEIYAI',
    '94.71': 'JAYAPURA',
}


def download_sql():
    """Download the raw SQL dump file from GitHub."""
    response = requests.get(
        'https://github.com/cahyadsn/wilayah/raw/refs/heads/master/db/wilayah.sql',
        timeout=30,
        headers={'User-Agent': user_agent},
    )
    response.raise_for_status()
    return response.iter_lines(decode_unicode=True)


def parse_sql(lines):
    """Extract Kode Wilayah (province and regency) and name from the SQL dump file."""
    for line in lines:
        m = re.match(r"^\('(?P<code>[0-9]{2}([.][0-9]{2})?)','(?P<name>.*)'\)[;,]\s*\Z", line)
        if m:
            yield m.group('code'), m.group('name').strip()


if __name__ == '__main__':
    print('# List of provinces and cities/regencies in Indonesia')
    print('# Downloaded from https://github.com/cahyadsn/wilayah/tree/master/db')
    provinces = {}
    regencies = collections.defaultdict(dict)
    # Populate with the old names
    for code, name in old_regencies.items():
        province, regency = code.split('.')
        regencies[province][regency] = name
    # Add the downloaded data
    for code, name in parse_sql(download_sql()):
        if len(code) == 2:
            provinces[code] = name
        elif len(code) == 5:
            regencies[code[:2]][code[-2:]] = name
    # Print the results
    for province_code, province_name in sorted(provinces.items()):
        print(f'{province_code} name="{province_name}"')
        for regency_code, regency_name in sorted(regencies[province_code].items()):
            print(f'  {regency_code} name="{regency_name}"')
