import copy
import unittest
from core.shadbala_engine import COMPONENTS, MINIMUM_RUPAS, calculate_shadbala

def inputs(value=60.0):
    return {planet:{component:value for component in COMPONENTS} for planet in MINIMUM_RUPAS}

class ShadbalaTotalRegressionTests(unittest.TestCase):
    def test_aggregation_does_not_mutate_component_inputs(self):
        data=inputs(); before=copy.deepcopy(data)
        calculate_shadbala(data)
        self.assertEqual(data,before)
    def test_total_virupas_equal_sum_of_six_components(self):
        data=inputs(12.5); result=calculate_shadbala(data)
        for row in result["planets"].values():
            self.assertEqual(row["total_virupas"],75.0)
    def test_extra_component_is_rejected(self):
        data=inputs(); data["Sun"]["invented_bala"]=1
        with self.assertRaisesRegex(ValueError,"unsupported components"):
            calculate_shadbala(data)

if __name__=="__main__": unittest.main()
