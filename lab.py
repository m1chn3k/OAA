import re
from collections import defaultdict


class Column:
    def __init__(self, name, indexed=False):
        self.name = name
        self.indexed = indexed


class Table:
    def __init__(self, name, columns):
        self.name = name
        self.columns = columns              
        self.rows = []                      
        self.indexes = {}                   

        for col in columns:
            if col.indexed:
                self.indexes[col.name] = defaultdict(list)

    def insert(self, values):
        row_id = len(self.rows)
        self.rows.append(values)

        for col in self.columns:
            if col.indexed:
                idx = self.column_index(col.name)
                self.indexes[col.name][values[idx]].append(row_id)

    def column_index(self, column_name):
        for i, col in enumerate(self.columns):
            if col.name == column_name:
                return i
        raise Exception(f"Column {column_name} not found")


class Database:
    def __init__(self):
        self.tables = {}

    def create_table(self, name, columns):
        if name in self.tables:
            raise Exception(f"Table {name} already exists")
        self.tables[name] = Table(name, columns)

    def get_table(self, name):
        if name not in self.tables:
            raise Exception(f"Table {name} does not exist")
        return self.tables[name]


db = Database()



def parse_create(cmd):
    m = re.match(r'CREATE\s+(\w+)\s*\((.+)\)', cmd, re.I)
    if not m:
        raise Exception("Invalid CREATE syntax")

    table_name = m.group(1)
    columns_raw = m.group(2)

    columns = []
    for col in columns_raw.split(","):
        parts = col.strip().split()
        name = parts[0]
        indexed = len(parts) > 1 and parts[1].upper() == "INDEXED"
        columns.append(Column(name, indexed))

    return table_name, columns


def parse_insert(cmd):
    m = re.match(r'INSERT\s+(INTO\s+)?(\w+)\s*\((.+)\)', cmd, re.I)
    if not m:
        raise Exception("Invalid INSERT syntax")

    table_name = m.group(2)
    values = re.findall(r'"([^"]*)"', m.group(3))

    return table_name, values


def parse_select(cmd):
    select_re = re.compile(
        r'SELECT\s+FROM\s+(\w+)'
        r'(?:\s+LEFT_JOIN\s+(\w+)\s+ON\s+(\w+)\s*=\s*(\w+))?'
        r'(?:\s+WHERE\s+(\w+)\s*<\s*(\w+|"[^"]*"))?',
        re.I
    )

    m = select_re.match(cmd)
    if not m:
        raise Exception("Invalid SELECT syntax")

    return m.groups()



def execute_select(t1_name, t2_name, c1, c2, w_left, w_right):
    t1 = db.get_table(t1_name)

    result_columns = [col.name for col in t1.columns]
    result_rows = []

    if t2_name:
        t2 = db.get_table(t2_name)
        result_columns += [col.name for col in t2.columns]

        idx1 = t1.column_index(c1)
        idx2 = t2.column_index(c2)

        index = t2.indexes.get(c2)

        for r1 in t1.rows:
            key = r1[idx1]
            matched = False

            if index and key in index:
                for rid in index[key]:
                    r2 = t2.rows[rid]
                    result_rows.append(r1 + r2)
                    matched = True
            else:
                for r2 in t2.rows:
                    if r2[idx2] == key:
                        result_rows.append(r1 + r2)
                        matched = True

            if not matched:
                result_rows.append(r1 + [""] * len(t2.columns))
    else:
        result_rows = [row[:] for row in t1.rows]

    
    if w_left:
        def get_value(row, col):
            if col in result_columns:
                return row[result_columns.index(col)]
            raise Exception(f"Column {col} not found in result")

        if w_right.startswith('"'):
            w_right_val = w_right.strip('"')
            result_rows = [
                r for r in result_rows
                if get_value(r, w_left) < w_right_val
            ]
        else:
            result_rows = [
                r for r in result_rows
                if get_value(r, w_left) < get_value(r, w_right)
            ]

    print_table(result_columns, result_rows)




def print_table(headers, rows):
    widths = [len(h) for h in headers]

    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    print(sep)
    print("|" + "|".join(f" {headers[i].ljust(widths[i])} " for i in range(len(headers))) + "|")
    print(sep)

    for row in rows:
        print("|" + "|".join(f" {row[i].ljust(widths[i])} " for i in range(len(row))) + "|")

    print(sep)




buffer = ""
print("MiniDB ready. Type commands, end with ';'. Type exit; to quit.")

while True:
    line = input()
    buffer += line + " "

    if ";" not in buffer:
        continue

    command = buffer.split(";")[0].strip()
    buffer = ""

    if command.lower() == "exit":
        break

    try:
        if command.upper().startswith("CREATE"):
            name, cols = parse_create(command)
            db.create_table(name, cols)
            print(f"Table {name} has been created")

        elif command.upper().startswith("INSERT"):
            table, values = parse_insert(command)
            t = db.get_table(table)

            if len(values) != len(t.columns):
                raise Exception("Incorrect number of values")

            t.insert(values)
            print(f"1 row has been inserted into {table}")

        elif command.upper().startswith("SELECT"):
            args = parse_select(command)
            execute_select(*args)

        else:
            print("Unknown command")

    except Exception as e:
        print(f"Error: {e}")
