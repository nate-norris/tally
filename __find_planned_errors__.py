import os
import copy

from file_access.presets import MetricsPresets

class ProblemAssessment(object):

    def __init__(self, d, tt, fy, d1, fys1, d2, fys2):
        # standard for either object
        self.problem_dodic = d
        self.test_type = tt
        self.reporting_fy = fy

        # swappable components
        self.set1_dodic = d1
        self.set1_fy = fys1
        self.set2_dodic = d2
        self.set2_fy = fys2

    def __eq__(self, obj):

        instance_same = isinstance(obj, ProblemAssessment)
        standards_same =  (self.problem_dodic == obj.problem_dodic) and \
            (self.test_type == obj.test_type) and (self.reporting_fy == obj.reporting_fy)
        assessed_fys_same = (self.set1_fy == obj.set1_fy or self.set1_fy == obj.set2_fy) and \
            (self.set2_fy == obj.set1_fy or self.set2_fy == obj.set2_fy)
        assessed_dodics_same =  (self.set1_dodic == obj.set1_dodic or self.set1_dodic == obj.set2_dodic) and \
            (self.set2_dodic == obj.set1_dodic or self.set2_dodic == obj.set2_dodic)

        if instance_same and standards_same and assessed_fys_same and assessed_dodics_same:
            return True
        else:
            return False


print('CHECKING METRICS MASTER FUNDED_FY_DODICS FOR ISSUES\n\n')

path_to_master = r'Desktop\MAIN\Projects\AmmunitionSurveillance\Tally\tally\_data\master2021-10-25.xlsx'
p = os.path.join(os.environ['USERPROFILE'], path_to_master)
mp = MetricsPresets(p)

fys = ['FY'+str(x) for x in range(14,26)]
_assessmentsMain = mp.getTestsAndDodicsByFY(fys)

def displayPossibleRepeatsByReportingFY():
    fys.reverse() # start at back of list

    # create reporting dict
    _dictAssessmentsByReportingFY = dict()
    for fy in fys:
        _dictAssessmentsByReportingFY[fy] = {'Types':[], 'DODICs':[], 'OnRadarFY':[]}

    # populate reporting dict with funded reports by reporting FY
    for fy in fys:
        fy_dict = _assessmentsMain[fy]
        for i in range(len(fy_dict['Types'])): # iterate length of FY items
            if fy_dict['Funded'][i]:
                r = fy_dict['Reporting'][i] #str
                _dictAssessmentsByReportingFY[r]['Types'].append(fy_dict['Types'][i])
                _dictAssessmentsByReportingFY[r]['DODICs'].append(fy_dict['DODICs'][i])
                _dictAssessmentsByReportingFY[r]['OnRadarFY'].append(fy) #fy supposed to first be stated

    problems_executed_in_same_fy = list() #string showing possible errors
    problems_executed_in_same_fy_shortened = list()
    problem_assessments = list()

    for reporting_fy, _d in _dictAssessmentsByReportingFY.items():

        for i in range(len(_d['Types'])):

            # copy at reporting fy to compare all possible flags
            copy_dict = copy.deepcopy(_dictAssessmentsByReportingFY)
            d2 = copy_dict[reporting_fy]
            for k in range(len(d2['Types'])):
                if _d['Types'][i] == d2['Types'][k] and i != k: #same test type
                    error_this_dodic_comparison = False
                    for dodic in _d['DODICs'][i]: #check all dodics in list for similar
                        if dodic in d2['DODICs'][k] and not error_this_dodic_comparison: # same dodic dont check same k index

                            error_this_dodic_comparison = True # no longer check other dodics in comparison
                            s = ','
                            d1s = s.join(_d['DODICs'][i])
                            d2s = s.join(d2['DODICs'][k])
                
                            error_string = 'Assessment in '+_d['OnRadarFY'][i]+ \
                                ' contains DODIC '+ dodic+ \
                                ' in set ('+d1s+') similar to ('+ d2s+ ') in '+ d2['OnRadarFY'][k]+\
                                ' both reporting in '+reporting_fy+' with type '+ _d['Types'][i]
                            problems_executed_in_same_fy.append(error_string)

                            # show shortened version
                            pa = ProblemAssessment(dodic, _d['Types'][i], reporting_fy, _d['DODICs'][i], \
                                _d['OnRadarFY'][i], d2['DODICs'][k], d2['OnRadarFY'][k])
                            if pa not in problem_assessments:
                                problem_assessments.append(pa)
                                problems_executed_in_same_fy_shortened.append(error_string)

    print('displaying similar assesment type/DODICs with the same reporting fy that are funded\n')            
    for l in problems_executed_in_same_fy:
        print(l)

    print('\ndisplaying the same info with cross issues removed. keep in mind multiple instances of the same test type/reporting fy/similar dodic will be removed.\n')            
    for l in problems_executed_in_same_fy_shortened:
        print(l)

def displayConsecutiveGroupsBasedOffFY(base_fy, num_fy_checks_forward):
    ''' check number 2 '''
    # test type, dodic list: dont care about when reporting or funding
    # main_assessment_key = testtype:radar_fy:dodicscommas
    # values = list with additional assessment keys same as main 
    
    # update fy list to include fys starting at base going down to number of fys to check forward
    fys.reverse() # start at back of list
    base_index = fys.index(base_fy)
    fy_checks = list()
    for i in range(base_index, base_index+num_fy_checks_forward+1):
        fy_checks.append(fys[i])


    # create a dict of lists containing fy: list of assessment keys
    assessment_key_dict = dict()
    for fy in fy_checks:
        assessment_key_dict[fy] = list() #add a list for each new fy
        # add all keys for the assessments in this fy
        for i in range(len(_assessmentsMain[fy]['Types'])):
            tt = _assessmentsMain[fy]['Types'][i]
            s = ','
            dodics = s.join(_assessmentsMain[fy]['DODICs'][i])
            key = tt+':'+fy+':'+dodics
            assessment_key_dict[fy].append(key)

    # 
    comp_list_keys = assessment_key_dict[base_fy]
    base_keys_to_repeats = dict()
    for i, key in enumerate(comp_list_keys):
        base_keys_to_repeats[key] = list()
        tt, fy, dodics = key.split(':') #test type, fy, dodic in key
        dodic_list1 = dodics.split(',')


        # find same test type and similar dodics in any other keys including this fy
        #fy to list of keys
        # for k, v in enumerate(assessment_key_dict.items()):
        for fy2, keys_list2 in assessment_key_dict.items():
            # print(v[0], fy, i, k)
            # input('next')
            

            for k, key2 in enumerate(keys_list2):
                if i == k and fy == fy2: #comparing same index in base fy
                    continue

                tt2, fy2, dodics2 = key2.split(':')
                dodics_list2 = dodics2.split(',')
                
                
                if (tt == tt2): #same test type
                    is_dodic_found = False
                    for d in dodic_list1:
                        if d in dodics_list2 and not is_dodic_found:
                            base_keys_to_repeats[key].append(key2)
                            is_dodic_found = True #dont check next dodics
    title_string = "The following assessments in " + base_fy +" have identified similiar"
    title_string += " assessments down to " + fy_checks[-1] + ". Please verify all.\n"
    print(title_string)
    for key, keys in base_keys_to_repeats.items():
        if len(keys) > 0:
            print(key, ": ", keys)





print('Pick from the below options.....')
print('To display test types reporting in the same FY with similar DODICs enter 1...\n')
m2 = "To display groups of consecutive test types with similar DODICs enter 2, a comma "
m2 += "',', the FY to reference from, another comma ',', then the number of years to check forward."
m2 += " Example is '2,FY18,3'. Assessments with possible matches at the current FY and forward will contain the test type, "
m2 += "FY stated, and DODICs separated by a colon. Examples of a match will be displayed as such JST:FY14:A059 along with a "
m2 += "list of similar match keys\n"
print(m2)
decision = input(":")
print(decision)

if decision == '1':
    displayPossibleRepeatsByReportingFY()
elif decision[0] == '2':
    split = decision.split(',')
    displayConsecutiveGroupsBasedOffFY(split[1], int(split[2]))


# check consecutive fys and same fy up to n fys forward
# these checks will return true if it is the same test type and contains the same dodic
# funding is not considered nor is the reporting fy
# objects of assessments that match tt and similar dodic will be added to possible repeats under the main assessment