"""
Script to create a model of Senegal, modify some parameters, run the model and generate plots showing the
discrepancies between the model and data.
"""
import numpy as np
import fpsim as fp
import pandas as pd
import sciris as sc
import starsim as ss
import matplotlib.pyplot as pl
from fpsim import plotting as fpplt


class DataLoader(fp.DataLoader):
    def __init__(self, location='senegal'):
        super().__init__(location=location)
        return

    def read_data(self, location, filename, **kwargs):
        df = pd.read_csv(f'data/{filename}', **kwargs)
        return df


def make_pars():
    fp_pars = {}

    # Modify individual fecundity and exposure parameters
    # These adjust each woman's probability of conception and exposure to pregnancy.
    fp_pars['fecundity'] = ss.uniform(low=0.7, high=1.1)  # Personal fecundity distribution

    # Adjust contraceptive choice parameters
    fp_pars['prob_use_year'] = 2020  # Base year
    fp_pars['prob_use_trend_par'] = 0.01  # Time trend in contraceptive use - adjust this to get steeper/slower trend
    fp_pars['prob_use_intercept'] = -1.2  # Intercept for the probability of using contraception - shifts the mCPR level

    # Weights assigned to dictate preferences between methods:
    method_weights = dict(
        pill=1,
        iud=1,
        inj=2.2,
        cond=1.5,
        btl=1,
        wdraw=1,
        impl=1,
        othtrad=1,
        othmod=1,
    )
    fp_pars['method_weights'] = np.array([*method_weights.values()])  # Weights for the methods in method_list in methods.py (excluding 'none', so starting with 'pill' and ending in 'othmod').

    return fp_pars


def make_sim(pars=None, dataloader=None, stop=2021):
    if pars is None:
        pars = make_pars()
    if dataloader is None:
        dataloader = DataLoader()

    # Run the sim
    sim = fp.Sim(
        start=2000,
        stop=stop,
        n_agents=1000,
        dataloader=dataloader,
        pars=pars,
        analyzers=[fp.cpr_by_age(), fp.method_mix_by_age()],
    )

    return sim



if __name__ == '__main__':
    do_run = True  # Whether to run the sim or load from file
    country = 'senegal'
    if do_run:
        # Create simulation with parameters
        sim = make_sim()
        sim.run()
        # sc.saveobj(f'results/{country}_calib.sim', sim)
    else:
        sim = sc.loadobj(f'results/{country}_calib.sim')

    # Set options for plotting
    # sc.options(fontsize=20)  # Set fontsize
    plot_calib(sim, single_fig=True)
