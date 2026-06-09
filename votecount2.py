#better vote count, treats each ballot separately and assigns weights to votes (dynamically i guess idk actually lmao)

#stupid temp data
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

vote_list = [vote1, vote2, vote3, vote4, vote5, vote6, vote7, vote8, vote9, vote10, vote11, vote12, vote13, vote14, vote15, vote16, vote17, vote18, vote19, vote20]
# end of stupid temp data lmao

#IMPORTANT LIST OF ELECTED PEOPLE
elected = []

class Ballot: #actually is this dumb?
    def __init__(self, votes_in: list):
        self.__vote_amount__ = len(votes_in)
        self.__votesrank__ = votes_in #im a bit dumb so will just rank votes using a list and then use a different dictionary for the actual scores lmao
        self.__votes__ = {} #this might be unneccessary
        for candidate in votes_in:
            self.__votes__[candidate] = 1

    def read_nth(self, n: int): #primary vote has the index 0 cuz reasons
        try:
            return self.__votesrank__[n]
        except: 
            pass


#temp ballot generator, replace with csv reader eventually
ballots = []
for item in vote_list: 
    ballots.append(Ballot(item))


candidates_to_choose = 4 #testing with four chosen candidates first
vote_number = len(ballots)

#we calculate using the Droop quota the minimum vote threshold (the amount of people someone votes will not matter here ig, just n voters.)
quota_droop = (vote_number/(candidates_to_choose+1)) + 1

#makes candidate list
def ListCandidates(ballotlist: list): #makes a dict of all candidates
    candidate_list = {}
    for voter in ballotlist:
        for vote in voter:
            if vote not in candidate_list:
                candidate_list[vote] = 0
    
    return candidate_list


total_points = ListCandidates(ballots)
chosen = []
def STV_count():
    
    index = 0
    excess = 0
    #count votes
    for ballot in ballots:
        i = 0
        for candidate in ballot:
            




#debug stuff
print(quota_droop)
print(vote_number)



