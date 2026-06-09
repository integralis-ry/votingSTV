#janana bananas testing
#primary choices counted,

#Here we'd load ballots but rn just test data.


candidates_to_choose = 4 #testing with four chosen candidates first

#IMPORTANT LIST OF ELECTED PEOPLE
elected = []

#random votedata, bias to A and B, tried making different lengths too lol
vote1  = ["J","C","B","A","F","E"]
vote2  = ["B","F","A","J","C","H","E","K","D","I","G","L"]
vote3  = ["A","H","E","B","K","D","C","I","F","L","G","J"]
vote4  = ["G","A","D","B","L","E","I","C","H","F","J","K"]
vote5  = ["A","K","B","G","C","I","D","F","L","E","H","J"]
vote6  = ["D","A","L","B","H","C","G","J","E","I","F","K"]
vote7  = ["B","I","C","A","E","L","K","D","G","F","H","J"]
vote8  = ["E","B","A","D","J","C","H","L","F","I","G","K"]
vote9  = ["A","G","B","H","F","K","L","D","C","I","E","J"]
vote10 = ["C","A","J","B","D","I","H","E","G"]
vote11 = ["H","B","A","L","E","C","D","K","I","G","F","J"]
vote12 = ["A","E","B","I","G","D","L","H","F","C","K","J"]
vote13 = ["B","C","F","A","H","J","E","G","K"]
vote14 = ["I","A","B","D","C","K","F","H","L","E","G","J"]
vote15 = ["A","L","C","B","G","H","D","I","E","K","F","J"]
vote16 = ["F","A","B","E","J","D","H","C","I","L","G","K"]
vote17 = ["B","D","A","K","C","F","G","L","H","I","J","E"]
vote18 = ["A","C","I","B"]
vote19 = ["K","B","A","F","D","H","I","E","C","J","L","G"]
vote20 = ["A","J","B","C","L","D","G","H","I","F","K","E"]

#clunky but oh well
ballots = [vote1, vote2, vote3, vote4, vote5, vote6, vote7, vote8, vote9, vote10, vote11, vote12, vote13, vote14, vote15, vote16, vote17, vote18, vote19, vote20]
vote_number = len(ballots)

#we calculate using the Droop quota the minimum vote threshold (the amount of people someone votes will not matter here.)
quota_droop = (vote_number/(candidates_to_choose+1)) + 1

#makes candidate list
def ListCandidates(ballots: list): #makes a dict of all candidates
    candidate_list = {}
    for voter in ballots:
        for vote in voter:
            if vote not in candidate_list:
                candidate_list[vote] = 0
    
    return candidate_list



#count first voters,  nonsense
def FirstCount(vote_main_list: list, candidates: dict): #creates a vote dictionary. Should only be run on first count
    for voter in vote_main_list:
        primary_candidate = voter[0]
        candidates[primary_candidate] = candidates[primary_candidate] + 1

#FirstCount(vote_list, candidate_list)

#runs the STV counter i guess

candidate_points = ListCandidates(ballots) #actually a dictionary but oh well
chosen = []
def STV_count(ballots_in: list, candidate_points: dict):
    
    index = 0
    excess = 0

    addition = 1
    #put inside loop

    #count votes initially
    for ballot in ballots_in:
        candidate_points[ballot[index]] = candidate_points[ballot[index]] + addition

    #count winners
    

    #move points forward

    print(candidate_points)

STV_count(ballots,candidate_points)

#debugging
print(vote_number)
print(quota_droop)
#print(ballots)