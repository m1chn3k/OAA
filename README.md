The project implements a simplified relational data model with support for LEFT JOIN, column indexing, and basic SQL-like command parsing.

Features

console-based application (stdin / stdout);

in-memory data storage;

supported commands:

CREATE

INSERT

SELECT

LEFT_JOIN

WHERE

optional column indexing;

LEFT_JOIN optimization using indexes;

ASCII table formatting for query results;

basic input validation and error handling.

Limitations

all table columns have string type only;

only the < comparison operator is supported in WHERE;

data is not persisted between program runs;

indexes do not support range queries.

Requirements

Python 3.8+

no third-party libraries required

Running the Program
python lab.py


Commands are entered via the console and must end with a semicolon ;.

To exit the program:

exit;
