/**
 * @file test_solver.h
 * @author L. Lucas -- Roblot (lorenzo.lucas--roblot@ensiie.eu), J. Moronnoz (joel.moronnoz@ensiie.eu)
 * @brief This file implements some tests of the solver class
 * @version 1.5
 * @date 2025-04-30
 *
 * @copyright Copyright (c) 2025
 *
 */

#include <cxxtest/TestSuite.h>
#include <armadillo>
#include <complex>
#include "../solver.h"

/**
 * @brief Solver class test using CxxTest
 */
class TestSolver : public CxxTest::TestSuite 
{
    public:
    /**
     * @brief Test #00 - Tests getters with a null wave function (and null potential) with ftcs scheme
     * 
     */
    void testFTCS_zeros(void)
    {
        // Initializations of values
        double m, h, dx, dy, dt, nb_rows, nb_cols; Scheme scheme;
        m = 1; h = 1; dx = 1; dy = 1; dt= 0.000025; nb_rows = 4; nb_cols = 4; scheme = Scheme::FTCS;
        arma::mat psi_t_rPart, psi_t_iPart, v;
        psi_t_rPart.zeros(nb_rows,nb_cols);
        psi_t_iPart.zeros(nb_rows,nb_cols);
        v.zeros(nb_rows,nb_cols);

        // Calculation of psi_{t+dt}
        arma::cx_mat psi_t_dt_calc; arma::mat psi_t_dt_calc_rPart, psi_t_dt_calc_iPart;

        // Initialization of the Solver class
        Solver ftcs(m,h,dx,dy,dt,scheme,psi_t_rPart,psi_t_iPart,v);

        // Getting the result
        arma::mat psi_t_got_rPart = ftcs.getPsi_rPart();
        arma::mat psi_t_got_iPart = ftcs.getPsi_iPart();
        
        // Verification
        TS_ASSERT_DELTA(arma::norm(psi_t_got_rPart - psi_t_rPart), 0.0, 1e-16);
        TS_ASSERT_DELTA(arma::norm(psi_t_got_iPart - psi_t_iPart), 0.0, 1e-16);

    }
     /**
     * @brief Test #01 - Tests getters with the Attila matrix as the reel and imaginary parts of the wave function (and null potential) with ftcs scheme
     * 
     */
     void testFTCS_attila(void)
     {
         // Initializations of values
         double m, h, dx, dy, dt, nb_rows, nb_cols; Scheme scheme;
         m = 1; h = 1; dx = 1; dy = 1; dt= 0.000025; nb_rows = 4; nb_cols = 4; scheme = Scheme::FTCS;
         arma::mat psi_t_rPart, psi_t_iPart, v;
         psi_t_rPart.ones(nb_rows,nb_cols);
         psi_t_iPart.ones(nb_rows,nb_cols);
         v.zeros(nb_rows,nb_cols);
 
         // Calculation of psi_{t+dt}
         arma::cx_mat psi_t_dt_calc; arma::mat psi_t_dt_calc_rPart, psi_t_dt_calc_iPart;
 
         // Initialization of the Solver class
         Solver ftcs(m,h,dx,dy,dt,scheme,psi_t_rPart,psi_t_iPart,v);
 
         // Getting the result
         arma::mat psi_t_got_rPart = ftcs.getPsi_rPart();
         arma::mat psi_t_got_iPart = ftcs.getPsi_iPart();
         
         // Verification
         TS_ASSERT_DELTA(arma::norm(psi_t_got_rPart - psi_t_rPart), 0.0, 1e-14);
         TS_ASSERT_DELTA(arma::norm(psi_t_got_iPart - psi_t_iPart), 0.0, 1e-14);
 
     }
};
