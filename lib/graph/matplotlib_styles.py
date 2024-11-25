"""
Custom styles applied to matplotlib. Formats will be applied by calling
applyMatplotlibStyles within report scope.

Created on 25 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from functools import lru_cache
import matplotlib.pyplot as plt

@lru_cache(maxsize=1)
def applyMatplotlibStyles() -> None:
    """ Generic styles applied to generated graphs. Caches the result so the
    style is applied only once.

    :return: Return only necessary for caching with lru_cache
    :rtype: None
    """
     # Update rcParams
    plt.rcParams.update({
        'axes.labelsize': 'large',
        'axes.titlesize': 'medium',
        'xtick.labelsize': 'small',
        'ytick.labelsize': 'small',
        'legend.fontsize': 'small',
    })
    # plt.rcParams.update(plt.rcParamsDefault) #update styling
    
    # Apply default seaborn style
    plt.style.use('seaborn-v0_8-darkgrid')

    return None # returned for caching only