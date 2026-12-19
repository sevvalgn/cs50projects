// Implements a dictionary's functionality
#include <stdio.h>
#include <stdlib.h>
#include <ctype.h>
#include <stdbool.h>
#include <string.h>
#include <strings.h>

#include "dictionary.h"

// Represents a node in a hash table
typedef struct node
{
    char word[LENGTH + 1];
    struct node *next;
} node;

// TODO: Choose number of buckets in hash table
const unsigned int N = 1170;
int count = 0;

// Hash table
node *table[N];

// Returns true if word is in dictionary, else false
bool check(const char *word)
{
    // TODO
    node *cursor = table[hash(word)];
    if(cursor == NULL)
    {
        return false;
    }
    while(true)
    {
        if(cursor == NULL)
        {
            return false;
        }
        else if(strcasecmp(cursor->word, word) == 0)
        {
            return true;
        }
        else
        {
            cursor = cursor->next;
        }
    }
    return false;
}

// Hashes word to a number
unsigned int hash(const char *word)
{
    // TODO: Improve this hash function
    int lenght = strlen(word);
    int letter = toupper(word[0]) - 'A';
    return (lenght * 26 + letter) - 26;
}

// Loads dictionary into memory, returning true if successful, else false
bool load(const char *dictionary)
{
    // TODO
    FILE *source = fopen(dictionary, "r");
    if(source == NULL)
    {
        return false;
    }
    while(true)
    {
        node *n = malloc(sizeof(node));
        if(n == NULL)
        {
            fclose(source);
            return false;
        }
        int number = fscanf(source, "%s", n->word);
        if(number == EOF)
        {
            break;
        }
        unsigned int hashed = hash(n->word);
        if(table[hashed] != NULL )
        {
            n->next = table[hashed];
            table[hashed] = n;
        }
        else
        {
            table[hashed] = n;
            table[hashed]->next = NULL;
        }
        count++;
        }
    fclose(source);
   return true;
}

// Returns number of words in dictionary if loaded, else 0 if not yet loaded
unsigned int size(void)
{
    // TODO
    return count;
}

// Unloads dictionary from memory, returning true if successful, else false
bool unload(void)
{
    // TODO
     for(int i = 0; i < N; i++)
     {
        node *cursor = table[i];
        if(cursor == NULL)
        {
            continue;
        }
        while(true)
        {
            node *tmp = cursor;
            cursor = cursor->next;
            free(tmp);
            if(cursor == NULL)
            {
                break;
            }
        }
     }
    return true;
}
