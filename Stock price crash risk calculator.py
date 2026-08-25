# the packages needed for the project
from statistics import stdev

import pandas as pd
import numpy as np
import statsmodels.api as sm
from numpy.ma.extras import average
from scipy.stats import kurtosis, kurtosistest
from tabulate import tabulate
from pathlib import Path
import os


def main():
    #The user's chosen model, and the number of periods to be analyzed.
    model_choice_and_periods = model_and_periods()
    model, periods, model_name = model_choice_and_periods[0], model_choice_and_periods[1], model_choice_and_periods[2]

    # getting the excel sheets that contain the data and creating multiple data frames; one for each excel file
    dfs_and_paths = get_excels()
    data_frames, files_paths = dfs_and_paths[0], dfs_and_paths[1]

    # creating an empty data frame to be appended later with the results,
    # as well as generating titles for columns of that data frame, using each period's number as the title of the column with data for that period
    results_dataframe_and_column_titles = results_data_frame_creator(periods)
    results_dataframe, column_titles = results_dataframe_and_column_titles[0], results_dataframe_and_column_titles[1]

    # this loop will iterate over each data frame in the list of data frames provided
    for x in range(0, len(data_frames)):
        # applying the market model and calculating firm specific returns (denoted by w)
        w = firm_specific_return(data_frames[x], periods)
        # applying the model chosen by the user
        match model:
            case 1:
                crash_risk = extreme_negative_returns(w)
            case 2:
                crash_risk = negative_skewness(w)
            case 3:
                crash_risk = duvol(w)
            case 4:
                crash_risk = count(w)
            case 5:
                crash_risk = sigma(w)
            case 6:
                crash_risk = kurtos(w)
            case 7:
                crash_risk = Ret(w)
        # appending the empty results data frame with the results for one firm in each iteration
        final_result = results_into_data_frame(crash_risk, results_dataframe, column_titles, files_paths[x])
        # updating the results data frame so that it includes the most recent results added
        results_dataframe = final_result
        # creating an excel sheet with the final results
    results_dataframe.to_excel(f"{model_name}.xlsx", "sheet1", index=True)

    return results_dataframe


"""
gets the user's desired model and the number of periods for which the calculation of stock price crash risk is desired
:param: none
:returns: model choice and number of periods
:rtype: tuple of two ints and one string
"""
def model_and_periods() -> tuple[int,int]:
    choices = [
        ["1", "Likelihood of Extreme Negative Returns"],
        ["2", "Negative Skewness"],
        ["3", "Down to Up Volatility"],
        ["4", "Count"],
        ["5", "Sigma i.e. Standard deviation"],
        ["6", "Kurtosis"],
        ["7", "Mean"],
    ]
    print(
        tabulate(
            choices,
            headers=["Choice", "Crash Risk Model"],
            tablefmt="fancy_grid",
            numalign="center",
        )
    )

    while True:
        try:
            choice: int = int(input("Choose a Model to be used: "))
        except ValueError:  # user is allowed to use numbers only no words
            print("Please Insert a number")
            pass
        else:
            if choice not in range(1, 8):  # user choice should be any number from one to seven inclusive
                print("Invalid input")
                pass
            else:
                choice = choice
                match choice:
                    case 1:
                        model_name = "extreme_negative_returns"
                    case 2:
                        model_name = "negative_skewness"
                    case 3:
                        model_name = "duvol"
                    case 4:
                        model_name = "count"
                    case 5:
                        model_name = "sigma_standard_deviation"
                    case 6:
                        model_name = "kurtos"
                    case 7:
                        model_name = "Mean"
                break

    while True:
        try:
            periods: int = int(input("How many periods are there(quarters/years): "))
        except ValueError:  # user is allowed to use numbers only no words
            print("Please Insert a number")
            pass
        else:
            periods = periods
            break

    return choice, periods, model_name


"""
Uses the Excel files within the project folder to generate a list of data frames.
Uses the paths of these files to generate a list of file paths, 
which will later be used to extract the names of the Excel sheets and use them as row indexes in the data frame containing all the results.
:param: none
:returns: A list of data frames for companies for which stock price crash risk is to be calculated.
          a list of files' paths
:rtype: tuple of two lists
"""
def get_excels() -> tuple[list,list]:
    dir_path = Path("Firms_Data").resolve()
    data_files = list(dir_path.rglob("*.xlsx"))
    data_frames = [pd.read_excel(file) for file in data_files]
    return data_frames, data_files


"""
:param: number of periods
:returns: an empty data frame with periods as column titles
:returns: a list of columns titles
:rtype: a tuple of a data frame and a list

the empty data frame  will be appended in each iteration with the results
for each excel sheet(i.e results for each company)
"""
def results_data_frame_creator(periods: int):
    titles = [f"Period{i}" for i in range(1,periods+1)]
    results_df = pd.DataFrame(columns=titles)
    return results_df, titles


"""
:param: a data frame and the number of periods
:returns: lists of firm specific returns for each period for one company
:rtype: a list of lists

firm specific returns are used latter to apply one of the stock price crash risk models
to calculate the stock price crash risk in each period for one company
"""
def firm_specific_return(df, periods: int) -> list:
    list_of_resids = []
    for _ in range(0, periods):
        residuals = (
            sm.OLS(
                df.iloc[:, ((_ * 7) + 1) : ((_ * 7) + 2)],
                sm.add_constant(df.iloc[:, ((_ * 7) + 2) : ((_ * 7) + 7)]),
                missing="drop",
            )
            .fit()
            .resid
        )
        list_of_resids.append([residuals])
    single_w =[]
    ws = []
    for list in list_of_resids:
        for residual in list:
            for i in residual:
                if (1+i) <= 0:  # if 1+ the residual is zero or negative number, we can't take the natural log
                    single_w.append("NAN")
                else:
                    single_w.append(np.log(1+i))
            ws.append(single_w)
            single_w = []
    return ws


# applying the first model (extreme negative returns)
"""
:param: a list of lists of firm specific returns for each period.
:returns: a list of  values of stock price crash risk variable for each period.
:rtype: a list of ints
"""
def extreme_negative_returns(ws: list) -> list:
    deviations = []
    deviation = []
    crashes = []
    each_crash = []
    period_likelihood = []

    for list_of_returns in ws:
        for each_return in list_of_returns:
            try:
                # to catch any NAN inside list of returns, if there is a NAN inside that list,
                # this means we can't calculate crash risk for this entire period, because if there is a NAN
                # this means we couldn't take natural log in the previous step (I.e., 1 + residual <=0)
                sum(list_of_returns)
            except TypeError:
                z = "NAN"
                deviation.append(z)
            else:
                # if the sum of list of returns equal 0 this indicates an issue in the data, and we can't use it to
                # calculate crash risk for this entire period, it means the residuals from the previous regression model
                # are all 0, thus we need to tell the user there is an issue with the data in this specific period.
                if sum(list_of_returns) == 0:
                    z = "NAN"
                    deviation.append(z)
                else:
                    z = (each_return - np.mean(list_of_returns)) / (np.std(list_of_returns))
                    deviation.append(z)
        deviations.append(deviation)
        deviation = []

    for deviation_list in deviations:
        for each_deviation in deviation_list:
            try:
                if each_deviation <= -3.09:
                    each_crash.append(1)
                elif each_deviation > -3.09:
                    each_crash.append(0)
            # TypeError means there is a NAN in the deviation_list that python can't compare with -3.09
            # and we can't calculate a crash risk for this period
            except TypeError:
                each_crash.append("NAN")
        crashes.append(each_crash)
        each_crash = []


    for crashes_list in crashes:
        # we don't calculate a crash risk for this period, and we tell the user there is an issue with the data
        # by returning NAN for that specific period
        if "NAN" in crashes_list:
            period_likelihood.append("NAN")
        elif 1 in crashes_list:
            period_likelihood.append(1)
        else:
            period_likelihood.append(0)
    return period_likelihood

# applying the second model negative skewness
"""
:param: a list of lists of firm specific returns in each period for one company .
:returns: a list of values of stock price crash risk variable for each period
:rtype: a list of floats
"""
def negative_skewness(ws: list) -> list:
    list_of_elements = []
    w_to_third_power = []
    w_to_second_power = []
    ncskews = []

    for l in ws:
        for i in l:
            try:
                sum(l)
            # to catch any NAN inside l, if there is a NAN inside l,
            # this means we can't calculate crash risk for this entire period
            except TypeError:
                list_of_elements.append("NAN")
            else:
                # if the sum of l equals 0 this indicates an issue in the data, and we can't use it to calculate crash
                # risk for this entire period, it means the residuals from the previous regression model are all 0,
                # thus we need to tell the user there is an issue with the data in this specific period.
                if sum(l) == 0:
                    list_of_elements.append("NAN")
                else:
                    list_of_elements.append(pow(i, 3))
        w_to_third_power.append(list_of_elements)
        list_of_elements = []


    for l in ws:
        for i in l:
            try:
                sum(l)
            except TypeError:
                list_of_elements.append("NAN")
            else:
                if sum(l) ==0:
                    list_of_elements.append("NAN")
                else:
                    list_of_elements.append(pow(i, 2))
        w_to_second_power.append(list_of_elements)
        list_of_elements = []

    for x in range(0, len(ws)):
        try:
            ncskew = (
                -1
                * ((len(ws[x]) * pow((len(ws[x]) - 1), 3 / 2) * sum(w_to_third_power[x])))
            ) / (
                (len(ws[x]) - 1) * (len(ws[x]) - 2) * pow(sum(w_to_second_power[x]), 3 / 2)
            )
            # -[n ((n-1)^3/2) * (sum(w^3)) ] / [(n-1)(n-2) ((sum(w^2))^3/2 ] this is the equation we are applying above
            ncskew = round(ncskew, 4)
            ncskews.append(ncskew)
        # TypeError to catch any NAN in w_to_third/second power,
        # which means we can't calculate NCSKEW for this specific period
        except TypeError:
            ncskew = "NAN"
            ncskews.append(ncskew)
    return ncskews


# applying down to up volatility model
"""
:param: a list of lists of firm specific returns.
:returns: a list of values of stock price crash risk variable
:rtype: a list of floats
"""
def duvol(ws: list) -> list:
    ws_means =[]
    ups = []
    downs = []
    period_ups = []
    period_downs = []
    ups_to_second_power = []
    downs_to_second_power = []
    all_ups_to_power2 = []
    all_downs_to_power2 = []
    duvols = []

    for l in ws:
        try:
            sum(l)
        except TypeError:
            ws_means.append("NAN")
        else:
            if sum(l) == 0:
                ws_means.append("NAN")
            else:
                ws_means.append(np.mean(l))

    for x in range(0, len(ws)):
        for i in ws[x]:
            try:
                if i > ws_means[x]:
                    ups.append(i)
            # if ws_means[x} == NAN it will generate typerror which means
            # no crash risk can be calculated for this period
            except TypeError:
                ups.append("NAN")
            else:
                try:
                    if i < ws_means[x]:
                        downs.append(i)
                except TypeError:
                    downs.append("NAN")
        period_ups.append(ups)
        period_downs.append(downs)
        ups = []
        downs = []

    for x in range(0, len(ws)):
        for i in period_ups[x]:
            try:
                ups_to_second_power.append(pow(i, 2))
            # any NAN in ups_to_second_power means no crash risk can be calulated
            except TypeError:
                ups_to_second_power.append("NAN")
        for i in period_downs[x]:
            try:
                downs_to_second_power.append(pow(i, 2))
            except TypeError:
                downs_to_second_power.append("NAN")
        all_ups_to_power2.append(ups_to_second_power)
        all_downs_to_power2.append(downs_to_second_power)
        ups_to_second_power = []
        downs_to_second_power = []

    for x in range(0, len(ws)):
        try:
            # duvol = log[ (n_ups -1) * sum(w_downs^2) / (n_dwons -1)*sum(w_ups^2)
            d_to_u = ((len(period_ups[x]) - 1) * sum(all_downs_to_power2[x])) / (
                (len(period_downs[x]) - 1) * (sum(all_ups_to_power2[x]))
            )
            volatility = round(np.log(d_to_u), 4)
            duvols.append(volatility)
        # a TypeError means there is a NAN inside one of our lists above which means
        # no crash risk can be calculated for this period
        except TypeError:
            volatility = "NAN"
            duvols.append(volatility)
    return duvols


# applying count model
"""
:param: a list of lists of firm specific returns.
:returns: a list of values of stock price crash risk variable
:rtype: a list of integers
"""
def count(ws: list) -> list:
    period_upside_frequencies = []
    period_downside_frequencies = []
    all_upside_frequencies = []
    all_downside_frequencies = []
    z_score = []
    z_scores = []
    counts = []

    for l in ws:
        for i in l:
            try:
                sum(l)
            except TypeError:
                z_score.append("NAN")
            else:
                if sum(l) == 0:
                    z_score.append("NAN")
                else:
                    z = (i - np.mean(l)) / (np.std(l))
                    z_score.append(z)
        z_scores.append(z_score)
        z_score = []

    for l in z_scores:
        if "NAN" in l:
            all_upside_frequencies.append("NAN")
            all_downside_frequencies.append("NAN")
        else:
            for z in l:
                if z >= 3.09:
                    period_upside_frequencies.append(z)
                elif z <= -3.09:
                    period_downside_frequencies.append(z)
                else:
                    z = z
            all_upside_frequencies.append(period_upside_frequencies)
            all_downside_frequencies.append(period_downside_frequencies)
            period_upside_frequencies = []
            period_downside_frequencies = []

    for x in range(0, len(ws)):
        if "NAN" in all_upside_frequencies[x] or "NAN" in all_downside_frequencies[x]:
            counts.append("NAN")
        else:
            counts.append(len(all_downside_frequencies[x]) - len(all_upside_frequencies[x]))
    return counts

"""
:param: a list of lists of firm specific returns.
:returns: a list of values of Standard deviation of firm specific returns
:rtype: a list of floats
"""
def sigma(ws: list) -> list:
    sigma_list = []
    for l in ws:
        try:
            sum(l)
        except TypeError:
            sigma_list.append("NaN")
        else:
            if sum(l) == 0:
                sigma_list.append("NaN")
            else:
                sigma_list.append(stdev(l))
    return sigma_list

"""
:param: a list of lists of firm specific returns.
:returns: a list of values of Kurtosis of firm specific returns
:rtype: a list of floats
"""
def kurtos(ws: list) -> list:
    list_of_kurosis = []
    for l in ws:
        try:
            sum(l)
        except TypeError:
            list_of_kurosis.append("NaN")
        else:
            if sum(l) == 0:
                list_of_kurosis.append("NaN")
            else:
                list_of_kurosis.append(kurtosis(l))
    return list_of_kurosis

"""
:param: a list of lists of firm specific returns.
:returns: a list of values of Average of firm specific returns
:rtype: a list of floats
"""
def Ret(ws: list) -> list:
    list_of_Rets = []
    for l in ws:
        try:
            sum(l)
        except TypeError:
            list_of_Rets.append("NaN")
        else:
            if sum(l) == 0:
                list_of_Rets.append("NaN")
            else:
                list_of_Rets.append(average(l))
    return list_of_Rets

"""
:param: a list of values of stock price crash risk calculated for each period
        a results data frame that will be appended with the results list
        a list of column titles (titles are the numbers of periods)
        a file path
:returns: a data frame with the results, and titles as columns names, and
        company name extracted from the file path as the row index
:rtype: data frame
"""
def results_into_data_frame(results: list, results_dataframe, titles: list, firm_index: str):
    #extracting company name from file path
    name_and_path = os.path.basename(str(firm_index))
    firm, path = os.path.splitext(name_and_path)
    #creating a new data frame that includes the results
    results = pd.DataFrame(results)
    results = results.transpose()
    results.columns = titles
    results.index = [firm]
    #filtering data frames from NAs
    results_filtered = results.dropna(axis=1, how="all")
    results_dataframe_filtered = results_dataframe.dropna(axis=1, how="all")
    #appending prreviuosly created results data frame with the data frame of the results calculated
    final_results_dataframe = results_dataframe_filtered._append(results_filtered)

    return final_results_dataframe

if __name__ == "__main__":
    print(main())
