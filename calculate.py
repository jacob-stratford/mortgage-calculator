# This code analyses the cost through time of buying a house
# J <3 S

'''
Assumptions of the simulation:
- You spend the same amount of money each month on housing + savings
- Anything that doesn't go to housing goes to savings
- You drain your savings when you buy a house

There are several separate stages of buying the house

Stage 1 - save for a down payment (includes paying rent, can include investment returns)

Setup for Stage 2: take out a loan, calculate the mortgage payment, add insurance costs if less than 20% down

Stage 2 - pay mortgage every month. Calculate how much goes to principal, how much to interest, insurance, extra payments

Setup for Stage 3: loan is paid off! Celebrate, start paying all extra money into mutual funds at 8%

Stage 3 - Invested money grows until the simulation ends

Generate Plots: Net worth through time


TODO:
- Add a line item for home maintanance/repair costs
- Allow for inputting different values for each stage (Assume income is greater in later stages, investing in lower-return assets pre home purchase, etc)

'''


import matplotlib.pyplot as plt
import numpy as np


class Schedule:
    def __init__(self,
            num_years,
            years_on_loan,
            monthly_savings,
            rent,
            house_price,
            months_delay,
            down_payment,
            interest_rate,
            insurance_rate,
            SnP500_rate,
            property_tax_rate
        ):

        self.num_years = num_years # years in simulation
        self.num_months = self.num_years * 12
        self.years_on_loan = years_on_loan
        self.net_worth = np.zeros(self.num_months + 1)
        self.net_worth[0] = down_payment
        self.monthly_savings = monthly_savings # how much money is spent on mortgage or rent or saving for a down payment, per month
        self.rent = rent
        self.house_price = house_price
        self.months_delay = months_delay
        self.name = 'delay-' + str(self.months_delay) + str('-months')
        self.down_payment = down_payment # Down payment saved at the start of simulation
        self.twenty_percent_down = self.house_price * 0.20
        self.interest_rate = interest_rate
        self.insurance_rate = insurance_rate
        self.SnP500_rate = SnP500_rate # default 0.08
        self.principal = np.zeros(self.num_months + 1)
        self.equity = np.zeros(self.num_months + 1)
        self.property_tax_rate = property_tax_rate
        self.property_tax_monthly = self.house_price * property_tax_rate / 12.0
        self.stock = np.zeros(self.num_months + 1)  
        self.month_house_paid_off = None

        
        
    def must_pay_insurance(self, equity):
        if equity >= self.twenty_percent_down:
            return False
        else:
            return True

    def calculate_insurance(self, principal):
        insurance = principal * self.insurance_rate / 12
        return insurance


    def calculate_mortgage(self):
        mortgage_monthly = (self.loan * self.interest_rate / 12.0) / (1 - (1 + self.interest_rate / 12.0) ** (- self.years_on_loan * 12))
        return mortgage_monthly


    def amortize(self):
        
        month = 0

        # stage 1: save a down payment:
        for ii in range(self.months_delay):
            month = month + 1
            self.down_payment = self.down_payment + self.monthly_savings - self.rent
            self.net_worth[month] = self.down_payment

        # checkpoint 1: finance a house:
        self.loan = self.house_price - self.down_payment
        self.mortgage = self.calculate_mortgage()
        self.equity[month] = self.down_payment
        self.principal[month] = self.loan

        # stage 2: pay mortgage, insurance, and extra payments
        while True:
            month = month + 1
            
            money_available = self.monthly_savings

            # pay mortgage (principal and interest)
            money_available = money_available - self.mortgage

            interest_amount = self.principal[month-1] * self.interest_rate / 12.0
            
            # update equity
            self.equity[month] = self.equity[month-1] + self.mortgage - interest_amount
            self.principal[month] = self.principal[month-1] - self.mortgage + interest_amount

            # pay insurance
            if self.must_pay_insurance(self.equity[month]):
                money_available = money_available - self.calculate_insurance(self.principal[month])

            # pay property tax
            money_available = money_available - self.property_tax_monthly

            if money_available < 0.0:
                print('error: mortgage is more than you can pay each month')
                quit()

            # pay extra
            self.equity[month] = self.equity[month] + money_available
            self.principal[month] = self.principal[month] - money_available
            self.net_worth[month] = self.equity[month]
            
            # Test whether principal is <= 0
            if self.principal[month] <= 0:
                print('paid off $' + str(self.house_price) + ' with down payment of ' + str(self.down_payment) + ' and montly mortgage of $' + str(self.mortgage) + ' in month ' + str(month))
                break


        # checkpoint 2 - The house is paid off - start putting money into the stock market 
        self.stock[month] = self.equity[month] - self.house_price 
        self.equity[month] = self.house_price
        self.equity[month+1:] = self.equity[month+1:] + self.house_price
        self.month_house_paid_off = month


        # stage 3 - invest into the stock market
        while True:
            month = month + 1
            self.stock[month] = self.stock[month-1]*(1+self.SnP500_rate/12) + self.monthly_savings - self.property_tax_monthly
            self.net_worth[month] = self.house_price + self.stock[month]
            if month >= self.num_months:
                break

        print('ended with a net worth of $' + str(self.net_worth[-1]))

        print('done')


    def return_net_worth(self):
        return self.net_worth

    def return_equity(self):
        return self.equity



class ScheduleSet:

    def __init__(self):
        self.schedule_list = []

    def add_schedule(self, schedule):
        self.schedule_list.append(schedule)

    def plot_all(self):
        for ii in range(len(self.schedule_list)):
            plt.plot(self.schedule_list[ii].return_net_worth())
            plt.plot([self.schedule_list[ii].month_house_paid_off, self.schedule_list[ii].month_house_paid_off], [self.schedule_list[ii].net_worth[self.schedule_list[ii].month_house_paid_off], 0])
        plt.title('Net Worth')
        plt.xlabel('Time (Months)')
        plt.ylabel('Net Worth ($)')

        plt.figure()
        for ii in range(len(self.schedule_list)):
            plt.plot(self.schedule_list[ii].return_equity())
        plt.title('Equity')
        plt.xlabel('Time (Months)')
        plt.ylabel('Net Worth ($)')
        

        plt.show()


def main():


    num_years = 40
    years_on_loan = 30
    monthly_savings = 3000
    rent = 1200.0
    house_price = 300000.0
    months_delay = 0
    down_payment = 0.0
    interest_rate = 0.07
    insurance_rate = 0.008
    SnP500_rate = 0.08
    property_tax_rate = 0.01

    schedule1 = Schedule(
            num_years,
            years_on_loan,
            monthly_savings,
            rent,
            house_price,
            months_delay,
            down_payment,
            interest_rate,
            insurance_rate,
            SnP500_rate,
            property_tax_rate)


    years_on_loan = 15
    interest_rate = 0.0600
    down_payment = 0.0
    schedule2 = Schedule(
            num_years,
            years_on_loan,
            monthly_savings,
            rent,
            house_price,
            months_delay,
            down_payment,
            interest_rate,
            insurance_rate,
            SnP500_rate,
            property_tax_rate)
    '''
    down_payment = 120000
    schedule3 = Schedule(
            num_years,
            years_on_loan,
            monthly_savings,
            rent,
            house_price,
            months_delay,
            down_payment,
            interest_rate,
            insurance_rate,
            SnP500_rate,
            property_tax_rate)

    down_payment = 150000
    schedule4 = Schedule(
            num_years,
            years_on_loan,
            monthly_savings,
            rent,
            house_price,
            months_delay,
            down_payment,
            interest_rate,
            insurance_rate,
            SnP500_rate,
            property_tax_rate)
    '''
    schedule1.amortize()
    schedule2.amortize()
    #schedule3.amortize()
    #schedule4.amortize()
    
    schedule_set = ScheduleSet()
    schedule_set.add_schedule(schedule1)
    schedule_set.add_schedule(schedule2)
    #schedule_set.add_schedule(schedule3)
    #schedule_set.add_schedule(schedule4)
    schedule_set.plot_all() 

    print('Now Running Simulation')


if __name__ == "__main__":
    main()




