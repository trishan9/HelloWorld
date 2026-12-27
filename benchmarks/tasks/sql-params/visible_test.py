from solution import sql


def test_params():
    age = 30
    assert sql(t"select * from t where age > {age}") == ("select * from t where age > ?", [30])
