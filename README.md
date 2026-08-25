# Stock-Price-Crash-Risk-Calculator

### Video Demo:  <https://www.youtube.com/watch?v=rQU3qFTdw14>
### Description:

Based on the user's selection of the desired model and the number of study periods (i.e., the number of years, quarters, half years, or months), **this programme calculates the value of the stock price crash risk variable for scientific research purposes**. It specifically uses the expanded market model described below as well as one of the four stock price crash risk measurement models used in the literature. It can also be used to calculate the mean, kurtosis, and standard deviation of firm-specific returns.

**Project files:**

- Requirements.txt: contains a list of the packages that must be installed in order for the project to work.
- Stock price crash risk calculator.py: contains the main code for the project.
- Two Excel sheet files (Firm1, Firm2) to test the project, each of which contains real data on the stock returns of two companies listed on the Egyptian Stock Exchange as well as the return on the EGX100 market index for 20 quarters, beginning with the first quarter of 2017 and ending with the fourth quarter of 2021.

### **How does it work?**

When you run the project, a table that contains seven options will appear on the screen, the user is prompted to choose one of the options. Each option represents one of the models used in the literature to calculate the value of the stock price crash risk variable for companies. the user must insert the model number of his/her choice as an integer rather than a word. After that, the program will prompt the user to specify the number of periods included, for example; in the case of the two sample files uploaded with the project, the user must insert 20. Similar to when choosing the model, the user must enter an integer rather than a word for the number of periods included. The program automatically reads all Excel files within the project folder and returns a data frame with the results printed on the screen, in addition to an Excel file titled "crash risk.xlsx", which also contains the results. Each column in the data frame returned by the program represents a period, while each row shows the results for one Excel sheet i.e., one company. To put it another way, each row shows the value of the stock price crash risk variable for one company in each period. For example, In the case of the two sample files submitted, the results Excel sheet must contain 20 columns titled(period 1, period 2 ...period 20) and two rows, a row for each company with the company name extracted from the Excel sheet name as the index of the row.

### ***Important Notes:***
- Before running the program, read the "TO DO" section below to understand how to organize the Excel files and where to store them.

- By default, the program reads the first sheet in each Excel file. Therefore, if your data are organized correctly but are not in the first sheet, the program will crash.

- If the program crashes, it is probably due to a problem with one of your Excel files or the way the data are organized within one of the Excel files.


## What is stock price crash risk and how is it calculated?

**Stock Price crash risk** refers to the likelihood that an abrupt, largescale decline in a firm’s stock price could occur. It is characterized by the occurrence of frequent extreme negative stock returns. In essence, it quantifies the likelihood of experiencing large negative outliers in the distribution of stock returns, indicating the potential for abrupt and substantial decreases in the stock's value.

According to the literature, the measurement of the probability of stock price crash risk is done as follows:

### First

Calculating firm-specific weekly/daily returns, estimated as the residuals from the following expanded market model:

r<sub>j,t</sub> =  α<sub>j</sub> + β<sub>1,j</sub> r<sub>m,t-2</sub> + β<sub>2,j</sub> r<sub>m,t-1</sub> + β<sub>3,j</sub> r<sub>m,t</sub> + β<sub>4,j</sub> r<sub>m,t+1</sub> + β<sub>5,j</sub> r<sub>m,t+2</sub> + e<sub>j,t</sub>

where r<sub>j,t</sub> is the return of firm j in week/day t and r<sub>m,t</sub> is the return on the CRSP value-weighted market return in week/day t. the firm-specific weekly/daily return for firm j in week/day t is calculated as the natural logarithm of one plus the residual return (w<sub>j,t</sub> = ln(1 + e<sub>j,t</sub>))

### Second

Those firm-specific returns are then used to calculate the value of stock price crash risk using one of the following models:

- ***The first measure*** is a binary crash risk measure, coded one if a firm experiences one or more firm-specific weekly/daily returns falling at least 3.09 standard deviations below its mean value in a given period, and zero otherwise.

- ***The second measure*** of crash risk is based on skewness (NSKEW). This measure captures the asymmetry of the return distribution and is frequently used in the literature. NSKEW is calculated by taking the negative of the third moment of firm-specific weekly/ daily returns for each period and normalising it by the standard deviation of firm-specific weekly/daily returns raised to the third power. Specifically, for each firm j in a given period , NSKEW is calculated as:

    NCSKEW = -[n (n-1)<sup>3/2</sup>  ∑w<sup>3</sup><sub>j,t</sub>] / [(n-1)(n-2) (∑w<sup>2</sup><sub>j,t</sub>)<sup>3/2</sup>]

    Where, n is the number of observations in that period, w is the firm specific return calculated above.

- ***The third measure*** of crash risk is the down-to-up volatility measure (DUVOL) of the crash likelihood. For each firm j over a given period , firm-specific weekly/daily returns are separated into two groups: ‘down’ weeks/days when the returns are below the period mean, and ‘up’ weeks/days when the returns are above the period mean. The standard deviation of firm-specific weekly/daily returns is calculated separately for each of these two groups. DUVOL is the natural logarithm of the ratio of the standard deviation in the ‘down’ weeks/days to the standard deviation in the ‘up’ weeks/days:

    DUVOL<sub>j,t</sub> = Log [(n<sub>u</sub> – 1) ∑<sub>Down</sub>W<sub>jt</sub><sup>2</sup>/(n<sub>d</sub> – 1) ∑<sub>UP</sub>W<sub>jt</sub><sup>2</sup>)]

    where n<sub>u</sub> is the number of observations of up weeks/days in that period, and n<sub>d</sub> is the number of observations of down weeks/days.

- ***The fourth measure*** is the number of weeks/days with negative extreme firm-specific weekly/daily returns ***minus*** the number of weeks/days with positive extreme firm-specific weekly/daily returns (COUNT). A firm-specific return is regarded as a negative (positive) extreme return if it exceeds 3.09 standard deviations below (above) the mean firm-specific weekly/daily return over the period.

## References:

- Bhargava, R., Faircloth, S., & Zeng, H. (2017). Takeover protection and stock price crash risk: Evidence from state antitakeover laws. ***Journal of Business Research, 70***, 177-184.

- Lee, S. M., Jiraporn, P., & Song, H. (2020). Customer concentration and stock price crash risk. ***Journal of Business Research, 110***, 327-346.

- DeFond, M. L., Hung, M., Li, S., & Li, Y. (2015). Does mandatory IFRS adoption affect crash risk?. ***The Accounting Review, 90***(1), 265-299.

- Habib, A., Hasan, M. M., & Jiang, H. (2018). Stock price crash risk: review of the empirical literature. ***Accounting & Finance, 58***, 211-251.

- Chen, C., Kim, J. B., & Yao, L. (2017). Earnings smoothing: does it exacerbate or constrain stock price crash risk?. ***Journal of Corporate Finance, 42***, 36-54.

## TODO:
1. Collect the data required for applying the market model described above.

2. Organize the data collected in step 1 in excel sheet files, create one excel sheet file for each firm, name the excel sheet with the name of the firm or its ID or number. The columns in each Excel sheet should be structured as follows:

    The data for the first period of the study are in columns 1 through 7.

    Date in Column 1, stock returns for the company for each week/day in Period 1 (i.e., Month 1, Quarter 1, Year 1, etc.) in Column 2. The remaining market model variables (such as the market return in week/day t-2, or market return in week/day t-1, etc.) are listed in columns 3 through 7.

    Data for the second period of the study are organised in columns 8 to 14 in a similar way to the data for period one, and so forth.

    You can see an example sheet here: <https://drive.google.com/drive/folders/1vTzXNp7C5frGah6xk32sFYydQ8gGIfrp?usp=sharing>

3. Create a folder inside the project directory and name it "Firms_Data". Place all the Excel files containing the data to be analyzed inside this folder. Otherwise, the program will crash because, according to line 135 of the code, this is the folder from which the program reads the Excel files.

4. Run the project's code, select the model to be used, and enter the number of periods to be used.

5. An Excel sheet titled with the name of the selected model will be created, containing the results for all firms in each period, with one firm per row. The results will also be displayed in the terminal.

6. If the result for any period is "NAN," it indicates that there is a problem with the data for that period, and you are advised to calculate the crash risk variable in that period manually to find the issue.

