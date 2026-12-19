import csv
import sys


def main():

    # TODO: Check for command-line usage
    if len(sys.argv) != 3:
        print("Invalid input.")
        sys.exit(1)

    # TODO: Read database file into a variable
    list = []
    try:
        db = open(sys.argv[1], "r")
        readerdb = csv.DictReader(db)
        for each in readerdb.fieldnames:
            if each != "name":
                list.append(each)
    except FileNotFoundError:
        print("The database doesnt exist.")

    # TODO: Read DNA sequence file into a variable
    try:
        with open(sys.argv[2]) as sequences:
            readerseq = sequences.read()
    except FileNotFoundError:
        print("Sequence file doesnt exist.")
    # TODO: Find longest match of each STR in DNA sequence
    strs = []
    for str in list:
        strs.append(longest_match(readerseq, str))
    # TODO: Check database for matching profiles

    found = False
    for row in readerdb:
        i = 0
        while i < len(list):
            if int(row[list[i]]) == strs[i]:
                found = True
            else:
                found = False
                break
            i += 1

        if found == True:
            print(row["name"])
            db.close()
            return
    if found == False:
        print("No match")


def longest_match(sequence, subsequence):
    """Returns length of longest run of subsequence in sequence."""

    # Initialize variables
    longest_run = 0
    subsequence_length = len(subsequence)
    sequence_length = len(sequence)

    # Check each character in sequence for most consecutive runs of subsequence
    for i in range(sequence_length):

        # Initialize count of consecutive runs
        count = 0

        # Check for a subsequence match in a "substring" (a subset of characters) within sequence
        # If a match, move substring to next potential match in sequence
        # Continue moving substring and checking for matches until out of consecutive matches
        while True:

            # Adjust substring start and end
            start = i + count * subsequence_length
            end = start + subsequence_length

            # If there is a match in the substring
            if sequence[start:end] == subsequence:
                count += 1

            # If there is no match in the substring
            else:
                break

        # Update most consecutive matches found
        longest_run = max(longest_run, count)

    # After checking for runs at each character in sequence, return longest run found
    return longest_run


main()
