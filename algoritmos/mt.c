#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdbool.h>

#define N 10000
#define TAPESIZE ((2 * N) + 10)

void filltape(int tape[]) {
	tape[0] = 4;
	for (int i = 1; i < TAPESIZE; i++) {
		tape[i] = 3;
	}
	for (int i = 1; i < (N + 1); i++) {
		tape[i] = 0;
		tape[i + N] = 1;
	}
	return;
}

void transition(char table[][5][4], int tape[], int state[]) {
	bool found = false;
	for (int j = 0; j < 5; j++) {
		if (j == state[1]) {
			state[1] = table[state[2]][j][1] - '0';
			tape[state[0]] = state[1];
			if (table[state[2]][j][2] == '1') state[0] = state[0] + 1;
			else state[0] = state[0] - 1;
			state[2] = table[state[2]][j][0] - '0';
			state[1] = tape[state[0]];
			found = true;
		}
		if (found == true) break;
	}
	return;
}

void runmachine(char table[][5][4], int tape[], int state[]) {
	int acceptstate = 5;
	int rejectstate = 6;
	bool finalstate = false;
	while (finalstate == false) {
		transition(table, tape, state);
		if (state[2] == rejectstate || state[2] == acceptstate) finalstate = true;
		if (finalstate == true) break;
	}
	if (state[2] == acceptstate) printf("palavra aceita\n");
	else printf("palavra rejeitada\n");
	return;
}

int main() {
	int tape[TAPESIZE];
	filltape(tape);
	for (int i = 0; i < TAPESIZE; i++) {
		printf("%d", tape[i]);
	}
	printf("\n");
	// headpos, curchar, curstate
	int state[3] = {0, tape[0], 0};
	// transition table
	char table[7][5][4] = {
		{"641", "641", "641", "641", "141"}, // correct
		{"221", "611", "121", "530", "641"}, // correct
		{"201", "321", "221", "631", "641"}, // correct
		{"601", "311", "321", "430", "641"}, // correct
		{"400", "410", "420", "631", "141"}, // correct
		{"500", "510", "520", "530", "540"}, // correct
		{"600", "610", "620", "630", "640"}  // correct
	};
	runmachine(table, tape, state);

	return 0;
}
