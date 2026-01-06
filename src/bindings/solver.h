/**
 * @file solver.h
 * @author L. Lucas -- Roblot (lorenzo.lucas--roblot@ensiie.eu), J. Moronnoz (joel.moronnoz@ensiie.eu)
 * @brief Interface of the solver class
 * @version 1.4
 * @date 2025-04-30
 *
 * @copyright Copyright (c) 2025
 */

#ifndef _SOLVER_H
#define _SOLVER_H

#include <iostream>
#include <armadillo>

/**
 * @brief Enumeration declaration to choose the scheme between FTCS, BTCS and CTCS
 * 
 */
enum Scheme {
  FTCS,
  BTCS,
  CTCS
};

/**
 * @brief Class that implements schemes to use the FTCS, BTCS and CTCS schemes
 * 
 */
class Solver {
  public:
    // Valued constructor Solver(m,h,dx,dy,dt,scheme,psi_t_rPart,psi_t_rPart,v)
    Solver(double,double,double,double,double,Scheme,arma::mat,arma::mat,arma::mat);

    // Return the value of real part of psi_t
    arma::mat getPsi_rPart();

    // Return the value of imaginary part of psi_t
    arma::mat getPsi_iPart();

    // Execute the scheme to calculate the value of psi_{t+dt}, according to the chosen _scheme
    void calcPsi();
    
  private:
    // The chosen scheme
    Scheme scheme;
    
    // Value of psi_t
    arma::cx_mat psi_t;

    // Value of the real part of psi_t
    arma::mat psi_t_rPart;

    // Value of the imaginary part of psi_t
    arma::mat psi_t_iPart;

    // Value of the potential V
    arma::mat v;

    // Stores the value of psi_{t+dt} in psi_t using the FTCS scheme
    void ftcs();

    // Stores the value of psi_{t+dt} in psi_t using the BTCS scheme
    void btcs();

    // Stores the value of psi_{t+dt} in psi_t using the CTCS scheme
    void ctcs();

    // Value of i * dt
    std::complex<double> h_factor;

    // Value of -1.0 / h
    double v_factor;

    // Value of - (h / (m * dx * dx)) - (h / (m * dy * dy))
    double p_terms;

    // Value of h / (2 * m * dx * dx)
    double cs_x_factor;

    // Value of h / (2 * m * dy * dy)
    double cs_y_factor;
};

#endif // _SOLVER_H