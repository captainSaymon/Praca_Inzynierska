from unittest.mock import MagicMock


class BasicTestUnitsMethods:

    @staticmethod
    def fake_db(data):
        db = MagicMock()
        db.execute.return_value.scalar_one_or_none.return_value = data
        db.execute.return_value.scalars.return_value.first.return_value = data
        return db