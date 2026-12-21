from unittest.mock import MagicMock


class BasicTestUnitsMethods:

    @staticmethod
    def fake_db(data):
        db = MagicMock()
        db.execute.return_value.scalars.return_value.first.return_value = data
        return db