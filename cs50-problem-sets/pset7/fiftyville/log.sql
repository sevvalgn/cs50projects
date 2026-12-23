-- Keep a log of any SQL queries you execute as you solve the mystery.
SELECT description FROM crime_scene_reports WHERE month = 7 AND day = 28 AND street = 'Humphrey Street';
. schema interviews
SELECT id, name, transcript FROM interviews WHERE transcript
LIKE '%bakery%' AND day = 28 AND month = 7 AND year = 2025;

-- To see the whole transcript:
SELECT id, name, transcript FROM interviews WHERE transcript
LIKE '%bakery%' AND day = 28 AND month = 7 AND year = 2025 AND name = 'Raymond';

.schema bakery_security_logs

SELECT id, hour, minute, license_plate, activity
FROM bakery_security_logs
WHERE day = 28 AND month = 7 AND year = 2025
AND hour > 9 AND minute > 15 AND hour < 11 AND minute < 25
AND activity = 'exit';

.schema atm_transactions
SELECT * FROM atm_transactions WHERE year = 2025 AND month = 7 AND day = 28 AND atm_location = 'Leggett Street';

.schema phone_calls

SELECT id, caller, receiver, duration FROM phone_calls WHERE day = 28 AND month = 7 AND year = 2025 AND duration < 60;

+-----+----------------+----------------+----------+
| id  |     caller     |    receiver    | duration |
+-----+----------------+----------------+----------+
| 221 | (130) 555-0289 | (996) 555-8899 |       51 |
| 224 | (499) 555-9472 | (892) 555-8872 |       36 |
| 233 | (367) 555-5533 | (375) 555-8161 |       45 |
| 251 | (499) 555-9472 | (717) 555-1342 |       50 |
| 254 | (286) 555-6063 | (676) 555-6554 |       43 |
| 255 | (770) 555-1861 | (725) 555-3243 |       49 |
| 261 | (031) 555-6622 | (910) 555-3251 |       38 |
| 279 | (826) 555-1652 | (066) 555-9701 |       55 |
| 281 | (338) 555-6650 | (704) 555-2131 |       54 |
+-----+----------------+----------------+----------+

SELECT * FROM airports
+--+------------+-----------+-------------+
|id|abbreviation| full_name |    city     |
+--+------------+-----------+-------------+
| 1|ORD         |O''Hare     |Chicago      |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 2|PEK         |Beijing    |Beijing      |
|  |            |Capital    |             |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 3|LAX         |Los Angeles|Los Angeles  |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 4|LGA         |LaGuardia  |New York City|
|  |            |Airport    |             |
+--+------------+-----------+-------------+
| 5|DFS         |Dallas/Fort|Dallas       |
|  |            |Worth      |             |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 6|BOS         |Logan      |Boston       |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 7|DXB         |Dubai      |Dubai        |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
| 8|CSF         |Fiftyville |Fiftyville   |
|  |            |Regional   |             |
|  |            |Airport    |             |
+--+------------+-----------+-------------+
| 9|HND         |Tokyo      |Tokyo        |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+
|10|CDG         |Charles de |Paris        |
|  |            |Gaulle     |             |
|  |            |Airport    |             |
+--+------------+-----------+-------------+
|11|SFO         |San Francis|San Francisco|
|  |            |co Internat|             |
|  |            |ional      |             |
|  |            |Airport    |             |
+--+------------+-----------+-------------+
|12|DEL         |Indira     |Delhi        |
|  |            |Gandhi     |             |
|  |            |Internation|             |
|  |            |al Airport |             |
+--+------------+-----------+-------------+

SELECT id, origin_airport_id, hour, minute, destination_airport_id FROM flights WHERE day = 28
AND month = 7 AND year = 2025 AND origin_airport_id = 8;

.schema passengers

SELECT * FROM bank_accounts WHERE account_number = 28500762 OR account_number = 28296815
OR account_number = 76054385 OR account_number = 49610011 OR account_number = 16153065
OR account_number = 86363979 OR account_number = 25506511 OR account_number = 81061156
OR account_number = 26013199;

SELECT * FROM people WHERE people.id IN (SELECT person_id FROM bank_accounts WHERE account_number = 28500762 OR account_number = 28296815
OR account_number = 76054385 OR account_number = 49610011 OR account_number = 16153065
OR account_number = 86363979 OR account_number = 25506511 OR account_number = 81061156
OR account_number = 26013199);


SELECT * FROM pAssengers WHERE passport_number = ' 5773159633' OR passport_number = '8304650265';
+-----------+-----------------+------+
| flight_id | passport_number | seat |
+-----------+-----------------+------+
|        36 |      5773159633 | 4A   |

SELECT * FROM flights WHERE id = 36;
+----+-------------------+----------------------+------+-------+-----+------+--------+
| id | origin_airport_id | destination_airpo... | year | month | day | hour | minute |
+----+-------------------+----------------------+------+-------+-----+------+--------+
| 36 |                 8 |                    4 | 2025 |     7 |  29 |    8 |     20 |
+----+-------------------+----------------------+------+-------+-----+------+--------+

SELECT * FROM people WHERE phone_number ='(375) 555-8161';
+--------+-------+----------------+-----------------+---------------+
|   id   | name  |  phone_number  | passport_number | license_plate |
+--------+-------+----------------+-----------------+---------------+
| 864400 | Robin | (375) 555-8161 | NULL            | 4V16VO0       |
+--------+-------+----------------+-----------------+---------------+
SELECT * FROM airports WHERE id = 4;
+----+--------------+-------------------+---------------+
| id | abbreviation |     full_name     |     city      |
+----+--------------+-------------------+---------------+
|  4 | LGA          | LaGuardia Airport | New York City |
+----+--------------+-------------------+---------------+

Theft of the CS50 duck took place at 10:15am at the Humphrey    |
|Street bakery. Interviews were conducted today with three       |
|witnesses who were present at the time – each of their interview|
|transcripts mentions the bakery.

I saw the |
|   |       |thief get into a car in the bakery parking lot and  |
|   |       |drive away


 I was walking by the ATM on       |
|   |       |Leggett Street and saw the thief there withdrawing  |
|   |       |some money. ATM on       |
|   |       |Leggett Street

they called    |
|   |       |someone who talked to them for less than a minute.  |
|   |       |In the call, I heard the thief say that they were   |
|   |       |planning to take the earliest flight out of
