import pandas as pd
import numpy as np
import random
from decimal import Decimal, ROUND_CEILING, ROUND_DOWN

#constants, don't change
NINE_PLACES = Decimal("0.000000001")
QUOTA_EPSILON = Decimal("0.000000001")
OMEGA = Decimal("0.000001")

def round_up_9(value):
    return value.quantize(
        NINE_PLACES,
        rounding=ROUND_CEILING
    )

def truncate_9(value):
    return value.quantize(
        NINE_PLACES,
        rounding=ROUND_DOWN
    )

#constants, DO CHANGE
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

    
# load candidates
all_candidates = []

for ballot in ballots:
    for candidate in ballot:
        if candidate not in all_candidates:
            all_candidates.append(candidate)

all_candidates.sort()

# Candidate states
hopeful = all_candidates.copy()
elected = []
excluded = []

# Meek keep factors
keep_factors = {
    candidate: Decimal("1")
    for candidate in all_candidates
}

# Meek calculation settings
MAX_ITERATIONS = 10000

# Logs
election_log = []
round_log = []
ballot_log = []

vote_number = len(ballots)

if candidates_to_choose <= 0:
    raise ValueError("Number of seats must be positive")

if candidates_to_choose >= len(all_candidates):
    raise ValueError(
        "Number of seats must be less than the number of candidates"
    )

print("Number of votes:", vote_number)
print("Number of seats:", candidates_to_choose)

def count_meek_votes():

    candidate_votes = {
        candidate: Decimal("0")
        for candidate in all_candidates
    }

    exhausted_votes = Decimal("0")

    for ballot in ballots:

        remaining_weight = Decimal("1")

        for candidate in ballot:

            if remaining_weight <= Decimal("0"):
                break

            keep_factor = keep_factors[candidate]

            transferred_votes = round_up_9(
                remaining_weight * keep_factor
            )

            candidate_votes[candidate] += transferred_votes

            remaining_weight -= transferred_votes

        exhausted_votes += remaining_weight

    return candidate_votes, exhausted_votes

def calculate_quota(candidate_votes):

    valid_votes = sum(
        candidate_votes.values(),
        Decimal("0")
    )

    quota = (
        truncate_9(
            valid_votes /
            Decimal(candidates_to_choose + 1)
        )
        + QUOTA_EPSILON
    )

    return quota


def adjust_keep_factors():

    global keep_factors

    previous_surplus = None

    for iteration in range(1, MAX_ITERATIONS + 1):

        # 1. Distribute all ballots using current keep factors
        candidate_votes, exhausted_votes = count_meek_votes()

        # 2. Calculate the current quota
        quota = calculate_quota(candidate_votes)

        # 3. Identify hopeful candidates who reach quota
        newly_elected = [
            candidate
            for candidate in hopeful
            if candidate_votes[candidate] >= quota
        ]

        # Elect all qualifying candidates
        for candidate in newly_elected:
            elect_candidate(
                candidate,
                candidate_votes,
                quota
            )

        # 4. Calculate total surplus of elected candidates
        total_surplus = sum(
            (
                candidate_votes[candidate] - quota
                for candidate in elected
            ),
            Decimal("0")
        )

        # Total surplus cannot be negative
        total_surplus = max(
            total_surplus,
            Decimal("0")
        )

        # 5. If someone was just elected,
        # count again before adjusting keep factors
        if newly_elected:

            previous_surplus = None

            if (
                len(elected) >= candidates_to_choose
                or len(elected) + len(hopeful)
                <= candidates_to_choose
            ):
                return (
                    candidate_votes,
                    exhausted_votes,
                    quota,
                    iteration,
                    total_surplus
                )

            continue

        # 6. Test whether surplus transfers are finished

        # Condition A: surplus is sufficiently small
        if total_surplus < OMEGA:

            return (
                candidate_votes,
                exhausted_votes,
                quota,
                iteration,
                total_surplus
            )

        # Condition B: surplus has stopped decreasing
        if (
            previous_surplus is not None
            and total_surplus >= previous_surplus
        ):

            return (
                candidate_votes,
                exhausted_votes,
                quota,
                iteration,
                total_surplus
            )

        # 7. Update keep factors for ALL elected candidates
        for candidate in elected:

            current_votes = candidate_votes[candidate]

            if current_votes <= Decimal("0"):
                raise ValueError(
                    f"Elected candidate {candidate} "
                    "has no votes"
                )

            # Multiply current keep factor by quota,
            # rounding up to nine decimal places
            product = round_up_9(
                keep_factors[candidate] * quota
            )

            # Divide by current candidate votes,
            # again rounding up to nine decimal places
            new_factor = round_up_9(
                product / current_votes
            )

            keep_factors[candidate] = new_factor

        # Remember this iteration's surplus
        previous_surplus = total_surplus

    raise RuntimeError(
        "Meek calculation failed to converge after "
        f"{MAX_ITERATIONS} iterations"
    )


def validate_vote_conservation(
    candidate_votes,
    exhausted_votes
):

    total = (
        sum(candidate_votes.values(), Decimal("0"))
        + exhausted_votes
    )

    expected = Decimal(vote_number)

    if total != expected:
        raise ValueError(
            f"Vote conservation error: "
            f"{total} != {expected}"
        )

def eliminate_candidate(candidate, current_votes, quota):

    print(f"\nEliminating {candidate}")

    election_log.append({
        "Round": round_number,
        "Candidate": candidate,
        "Action": "Eliminated",
        "Votes": current_votes[candidate],
        "Quota": quota,
        "Keep factor": Decimal("0")
    })

    excluded.append(candidate)
    hopeful.remove(candidate)

    keep_factors[candidate] = Decimal("0")

    for row in reversed(round_log):
        if (
            row["Round"] == round_number
            and row["Candidate"] == candidate
        ):
            row["Status"] = "Defeated"
            row["Keep factor"] = Decimal("0")
            break


def elect_candidate(candidate, current_votes, quota):

    print(f"\nElecting {candidate}")

    elected.append(candidate)
    hopeful.remove(candidate)

    election_log.append({
        "Round": round_number,
        "Candidate": candidate,
        "Action": "Elected",
        "Votes": current_votes[candidate],
        "Quota": quota,
        "Keep factor": keep_factors[candidate]
    })


    
def break_tie(tied_candidates, history, highest=True):

    for previous_round in reversed(history):

        previous_votes = {
            candidate: previous_round.get(candidate, Decimal("0"))
            for candidate in tied_candidates
        }

        target = (
            max(previous_votes.values())
            if highest
            else min(previous_votes.values())
        )

        remaining_tied = [
            candidate
            for candidate, votes in previous_votes.items()
            if votes == target
        ]

        if len(remaining_tied) == 1:
            print("Tie resolved using previous rounds.")
            return remaining_tied[0]

        tied_candidates = remaining_tied

    chosen = random.choice(tied_candidates)

    print("Tie unresolved. Random draw selects:", chosen)

    return chosen


def find_lowest_candidate(
    current_votes,
    history,
    total_surplus
):

    lowest_votes = min(
        current_votes[candidate]
        for candidate in hopeful
    )

    # Include candidates potentially affected
    # by the remaining transferable surplus
    tied = [
        candidate
        for candidate in hopeful
        if current_votes[candidate]
        <= lowest_votes + total_surplus
    ]

    if len(tied) == 1:
        return tied[0]

    return break_tie(
        tied,
        history,
        highest=False
    )



round_history = []

#ELECTION LOOP
round_history = []
round_number = 1

while len(elected) < candidates_to_choose:

    print("\n" + "=" * 35)
    print(f"ROUND {round_number}")
    print("=" * 35)

    seats_remaining = candidates_to_choose - len(elected)

    # If remaining candidates exactly fill remaining seats
    
    # If remaining candidates exactly fill remaining seats
    if len(hopeful) <= seats_remaining:

        current_votes, exhausted_votes = count_meek_votes()

        validate_vote_conservation(
            current_votes,
            exhausted_votes
        )

        current_quota = calculate_quota(current_votes)

        # Elect all remaining candidates
        for candidate in hopeful.copy():
            elect_candidate(
                candidate,
                current_votes,
                current_quota
            )

        # Check whether this round was already recorded
        existing_round_rows = [
            row for row in round_log
            if row["Round"] == round_number
        ]

        if existing_round_rows:

            # Update existing round results
            for row in existing_round_rows:
                if row["Candidate"] in elected:
                    row["Status"] = "Elected"

        else:

            # Record the final count-complete round
            for candidate in all_candidates:

                if candidate in excluded:
                    continue

                round_log.append({
                    "Round": round_number,
                    "Candidate": candidate,
                    "Votes": current_votes[candidate],
                    "Status": "Elected",
                    "Quota": current_quota,
                    "Keep factor": keep_factors[candidate],
                    "Iterations": 0
                })

            # Record final ballot allocations
            for i, ballot in enumerate(ballots):

                remaining_weight = Decimal("1")
                allocations = []

                for candidate in ballot:

                    if remaining_weight <= Decimal("0"):
                        break

                    transferred = round_up_9(
                        remaining_weight * keep_factors[candidate]
                    )

                    if transferred > Decimal("0"):
                        allocations.append(
                            f"{candidate}: {transferred:.9f}"
                        )

                    remaining_weight -= transferred

                ballot_log.append({
                    "Round": round_number,
                    "Ballot": i + 1,
                    "Allocations": "; ".join(allocations),
                    "Exhausted weight": remaining_weight,
                    "Preferences": "; ".join(ballot)
                })

        break


    # Recalculate all votes using Meek
    current_votes, exhausted_votes, current_quota, iterations, total_surplus = (
        adjust_keep_factors()
    )
    validate_vote_conservation(current_votes, exhausted_votes)

    print("Iterations:", iterations)
    print("Quota:", current_quota)
    print("Exhausted votes:", exhausted_votes)

    for candidate in all_candidates:

        if candidate in excluded:
            continue

        print(
            f"{candidate}: "
            f"{current_votes[candidate]:.6f} "
            f"(keep factor: {keep_factors[candidate]:.6f})"
        )

    # Save round results
    for candidate in all_candidates:

        if candidate in excluded:
            continue

        status = (
            "Elected"
            if candidate in elected
            else "Continuing"
        )

        round_log.append({
            "Round": round_number,
            "Candidate": candidate,
            "Votes": current_votes[candidate],
            "Status": status,
            "Quota": current_quota,
            "Keep factor": keep_factors[candidate],
            "Iterations": iterations
        })

        # Record ballot allocations
    for i, ballot in enumerate(ballots):

        remaining_weight = Decimal("1")
        allocations = []

        for candidate in ballot:

            if remaining_weight <= Decimal("0"):
                break

            transferred = round_up_9(
                remaining_weight * keep_factors[candidate]
            )

            if transferred > Decimal("0"):
                allocations.append(
                    f"{candidate}: {transferred:.9f}"
                )

            remaining_weight -= transferred

        ballot_log.append({
            "Round": round_number,
            "Ballot": i + 1,
            "Allocations": "; ".join(allocations),
            "Exhausted weight": remaining_weight,
            "Preferences": "; ".join(ballot)
        })

    # Save history for tie-breaking
    round_history.append(current_votes.copy())

    # Defeat remaining hopeful candidates if all seats are filled
    if len(elected) >= candidates_to_choose:

        for candidate in hopeful.copy():

            print(f"\nDefeating {candidate} (all seats filled)")

            election_log.append({
                "Round": round_number,
                "Candidate": candidate,
                "Action": "Defeated (all seats filled)",
                "Votes": current_votes[candidate],
                "Quota": current_quota,
                "Keep factor": Decimal("0")
            })

            excluded.append(candidate)
            hopeful.remove(candidate)
            keep_factors[candidate] = Decimal("0")

            # Update the final round's status
            for row in reversed(round_log):
                if (
                    row["Round"] == round_number
                    and row["Candidate"] == candidate
                ):
                    row["Status"] = "Defeated"
                    row["Keep factor"] = Decimal("0")
                    break

    # Check whether remaining candidates fill remaining seats
    seats_remaining = candidates_to_choose - len(elected)

    if len(hopeful) <= seats_remaining:
        continue

    # Nobody else reached quota and seats remain.
    # Eliminate the lowest candidate.
    loser = find_lowest_candidate(
        current_votes,
        round_history[:-1],
        total_surplus
    )

    eliminate_candidate(
        loser,
        current_votes,
        current_quota
    )

    round_number += 1

print("\n" + "=" * 35)
print("ELECTION FINISHED")
print("=" * 35)

print("\nELECTED CANDIDATES:")

for i, candidate in enumerate(elected, 1):
    print(f"{i}. {candidate}")

print("\nEXCLUDED CANDIDATES:")
for candidate in excluded:
    print(candidate)

# Export election log to Excel
# Export election log to Excel

round_df = pd.DataFrame(round_log)
log_df = pd.DataFrame(election_log)
ballot_df = pd.DataFrame(ballot_log)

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