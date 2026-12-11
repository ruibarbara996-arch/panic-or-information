import numpy as np

def posterior(prior, p_given_informed,p_given_noise, evidence):
    """P(informed | evidence).
    evidence: True if an informative 8-K was seen, False if not (a single value or a whole column)."""
    like_informed = np.where(evidence, p_given_informed, 1-p_given_informed)
    like_noise = np.where(evidence, p_given_noise, 1 - p_given_noise)
    return like_informed*prior / (like_informed*prior+like_noise*(1-prior))
