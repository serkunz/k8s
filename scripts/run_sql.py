import sys, json, oracledb

user, password, dsn, sql_file = sys.argv[1:5]
sql = open(sql_file).read().strip().rstrip(';')

with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
    with conn.cursor() as cur:
        cur.execute(sql)
        print(json.dumps(cur.fetchall(), default=str))
