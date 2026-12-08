"""共用的整數與染色體編碼檢查。"""

def _integer(value, minimum=0):
    return type(value) is int and value >= minimum


def validEncoding(individual, length):
    genes = individual.chromosome.genes
    return len(genes) == length and all(_integer(gene.value) for gene in genes)
