import pandas as pd
import numpy as np
import math
import random
from fractions import Fraction



#constants
election_filename = "Election form (test)(1-1).xlsx"
candidates_to_choose = 6
random.seed(42) #pre-determined random seed for auditing

#load from excel
election_excel =  pd.read_excel(election_filename)

# Column G = index 6
# Column H = index 7

vote_data = election_excel.iloc[:, 6]
cutoff_data = election_excel.iloc[:, 7]

ballots = []

for votes, cutoff in zip(vote_data, cutoff_data):
    ranked_candidates = str(votes).split(";")

    ranked_candidates = [
        candidate.strip()
        for candidate in ranked_candidates
        if candidate.strip()
    ]

    cutoff = int(cutoff)
    if cutoff < 1:
        raise ValueError("A ballot must rank at least one candidate")

    if cutoff > len(ranked_candidates):
        raise ValueError("Cutoff exceeds the number of ranked candidates")
    
    ranked_candidates = ranked_candidates[:cutoff]

    ballots.append(ranked_candidates)


# Every ballot initially has a weight of 1
ballot_weights = [Fraction(1) for ballot in ballots]
retained_votes = Fraction(0)

# load candidates
all_candidates = []

for ballot in ballots:
    for candidate in ballot:
        if candidate not in all_candidates:
            all_candidates.append(candidate)

all_candidates.sort()

continuing_candidates = all_candidates.copy()
elected = []
candidate_count = len(all_candidates)

#logs
election_log = []
round_log = []
ballot_log = []

vote_number = len(ballots)

if candidates_to_choose <= 0:
    raise ValueError("Number of seats must be positive")

if candidates_to_choose >= len(all_candidates):
    raise ValueError("Number of seats must be less than the number of candidates")

quota_droop = math.floor(vote_number / (candidates_to_choose + 1)) + 1
print("Number of votes:", vote_number)
print("Number of seats:", candidates_to_choose)
print("Droop quota:", quota_droop)


def count_votes():

    candidate_votes = {
        candidate: Fraction(0)
        for candidate in continuing_candidates
    }

    for i, ballot in enumerate(ballots):

        for candidate in ballot:

            if candidate in continuing_candidates:
                candidate_votes[candidate] += ballot_weights[i]
                break

    return candidate_votes

def transfer_surplus(candidate, current_votes):

    global retained_votes

    total_votes = current_votes[candidate]
    surplus = total_votes - quota_droop

    transfer_factor = surplus / total_votes

    retained = total_votes - surplus
    retained_votes += retained

    election_log.append({
    "Round": round_number,
    "Candidate": candidate,
    "Action": "Elected",
    "Total votes": total_votes,
    "Quota": quota_droop,
    "Retained votes": retained,
    "Surplus": surplus,
    "Transfer factor": transfer_factor
    })

    print(f"\nElecting {candidate}")
    print("Total votes:", float(total_votes))
    print("Retained votes:", float(retained))
    print("Surplus:", float(surplus))
    print("Transfer factor:", float(transfer_factor))

    for i, ballot in enumerate(ballots):

        assigned_candidate = None

        for preference in ballot:
            if preference in continuing_candidates:
                assigned_candidate = preference
                break

        if assigned_candidate == candidate:
            ballot_weights[i] *= transfer_factor

    elected.append(candidate)
    continuing_candidates.remove(candidate)

def eliminate_candidate(candidate, current_votes): 

    print(f"\nEliminating {candidate}")

    election_log.append({
    "Round": round_number,
    "Candidate": candidate,
    "Action": "Eliminated",
    "Votes": current_votes[candidate],
    "Quota": quota_droop,
    "Retained votes": 0,
    "Surplus": 0,
    "Transfer factor": 0
    })

    continuing_candidates.remove(candidate)


def break_tie(tied_candidates, history, highest=True):

    # Look backwards through previous rounds
    for previous_round in reversed(history):

        previous_votes = {
            candidate: previous_round[candidate]
            for candidate in tied_candidates
        }

        if highest:
            target = max(previous_votes.values())
        else:
            target = min(previous_votes.values())

        remaining_tied = [
            candidate
            for candidate, votes in previous_votes.items()
            if votes == target
        ]

        if len(remaining_tied) == 1:
            print("Tie resolved using previous rounds.")
            return remaining_tied[0]

        tied_candidates = remaining_tied

    # Still tied: random draw
    chosen = random.choice(tied_candidates)

    print("Tie unresolved. Random draw selects:", chosen)

    return chosen

def find_lowest_candidate(current_votes, history):

    lowest_candidates = [
        candidate
        for candidate, votes in current_votes.items()
        if votes == min(current_votes.values())
    ]

    if len(lowest_candidates) == 1:
        return lowest_candidates[0]

    return break_tie(lowest_candidates, history, highest=False)


def candidates_reaching_quota(current_votes):

    qualified = []

    for candidate, votes in current_votes.items():

        if votes >= quota_droop:
            qualified.append(candidate)

    return qualified

def count_exhausted_ballots():

    exhausted = Fraction(0)

    for i, ballot in enumerate(ballots):

        has_continuing_candidate = any(
            candidate in continuing_candidates
            for candidate in ballot
        )

        if not has_continuing_candidate:
            exhausted += ballot_weights[i]

    return exhausted

round_history = []

# MAIN ELECTION LOOP

round_number = 1

while len(elected) < candidates_to_choose:

    print(f"\n{'='*35}")
    print(f"ROUND {round_number}")
    print(f"{'='*35}")

    # Check whether remaining candidates fill the remaining seats
    seats_remaining = candidates_to_choose - len(elected)

    if len(continuing_candidates) <= seats_remaining:
        for candidate in continuing_candidates.copy():
            elected.append(candidate)

            election_log.append({
                "Round": round_number,
                "Candidate": candidate,
                "Action": "Elected (remaining seats)",
                "Votes": None,
                "Quota": quota_droop,
                "Retained votes": None,
                "Surplus": None,
                "Transfer factor": None
            })

            print(f"{candidate} elected (remaining seats)")

        break

    # Count current votes
    current_votes = count_votes()
    for i, ballot in enumerate(ballots):

        assigned_candidate = None

        for preference in ballot:
            if preference in continuing_candidates:
                assigned_candidate = preference
                break

        ballot_log.append({
            "Round": round_number,
            "Ballot": i + 1,
            "Assigned candidate": assigned_candidate,
            "Weight": ballot_weights[i],
            "Preferences": "; ".join(ballot)
        })

    for candidate, votes in current_votes.items():

        round_log.append({
            "Round": round_number,
            "Candidate": candidate,
            "Votes": votes,
            "Status": "Continuing",
            "Quota": quota_droop
        })

    print("Exhausted votes:", float(count_exhausted_ballots()))

    for candidate, votes in current_votes.items():
        print(f"{candidate}: {float(votes):.4f}")

    total_active = sum(current_votes.values())
    total_exhausted = count_exhausted_ballots()

    total_conserved = total_active + total_exhausted + retained_votes
    if total_conserved != vote_number:
        raise ValueError(
            f"Vote conservation error in round {round_number}: "
            f"{float(total_conserved)} != {vote_number}"
        )

    print("Active votes:", float(total_active))
    print("Exhausted votes:", float(total_exhausted))
    print("Retained votes:", float(retained_votes))
    print("Vote conservation:", float(total_conserved))

    # Check who reaches quota
    qualified = candidates_reaching_quota(current_votes)

    if qualified:

        # Select the qualified candidate with the most votes
        highest_votes = max(current_votes[c] for c in qualified)

        tied = [
            c for c in qualified
            if current_votes[c] == highest_votes
        ]

        if len(tied) > 1:
            candidate = break_tie(tied, round_history, highest=True)
        else:
            candidate = tied[0]

        transfer_surplus(candidate, current_votes)

    else:

        # Nobody reached quota: eliminate the lowest candidate
        loser = find_lowest_candidate(current_votes, round_history)

        eliminate_candidate(loser, current_votes)

    # Save this round for future tie-breaking


    round_history.append(current_votes.copy())
    round_number += 1


print("\n" + "="*35)
print("ELECTION FINISHED")
print("="*35)

print("\nELECTED CANDIDATES:")

for i, candidate in enumerate(elected, 1):
    print(f"{i}. {candidate}")


# Export election log to Excel

round_df = pd.DataFrame(round_log)
log_df = pd.DataFrame(election_log)
ballot_df = pd.DataFrame(ballot_log)

ballot_df["Weight"] = ballot_df["Weight"].apply(float)

# Convert Fraction values to floats, preserving None values
for column in ["Votes", "Total votes", "Surplus",
               "Transfer factor", "Retained votes"]:

    if column in round_df.columns:
        round_df[column] = round_df[column].apply(
            lambda x: float(x) if isinstance(x, Fraction) else x
        )

    if column in log_df.columns:
        log_df[column] = log_df[column].apply(
            lambda x: float(x) if isinstance(x, Fraction) else x
        )

with pd.ExcelWriter("Election_Audit_Log.xlsx") as writer:

    log_df.to_excel(
        writer,
        sheet_name="Election Events",
        index=False
    )

    round_df.to_excel(
        writer,
        sheet_name="Round Results",
        index=False
    )

    ballot_df.to_excel(
    writer,
    sheet_name="Ballot Transfers",
    index=False
    )

print("\nElection audit log exported!")