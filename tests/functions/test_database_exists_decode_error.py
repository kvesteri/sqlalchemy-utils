from unittest import mock

import pytest

from sqlalchemy_utils import database_exists


@pytest.mark.parametrize(('row', 'expected'), [(1, True), (None, False)])
def test_postgresql_connection_error_that_cannot_be_decoded(row, expected):
    # A non UTF-8 "database does not exist" message makes psycopg2 raise
    # UnicodeDecodeError, so the next database has to be tried.
    error = UnicodeDecodeError('utf-8', b'\xe3', 0, 1, 'invalid continuation byte')
    with mock.patch(
        'sqlalchemy_utils.functions.database._get_scalar_result',
        side_effect=[error, row],
    ):
        assert database_exists('postgresql://localhost/db_name') is expected
