/**
 * @file solver.cpp
 * @author L. Lucas -- Roblot (lorenzo.lucas--roblot@ensiie.eu), J. Moronnoz (joel.moronnoz@ensiie.eu)
 * @brief Class of the solver
 * @version 1.6
 * @date 2025-05-01
 *
 * @copyright Copyright (c) 2025
 *
 */

#include "solver.h"
#include <armadillo>
#include <complex>
#include <assert.h>

/**
 * @brief Valued constructor of a new Solver::Solver object
 *
 */
Solver::Solver(double _m, double _h, double _dx, double _dy, double _dt, Scheme _scheme, arma::mat _psi_rPart, arma::mat _psi_iPart, arma::mat _v) 
    : scheme(_scheme), psi_t_rPart(_psi_rPart), psi_t_iPart(_psi_iPart), v(_v)
{
    // Check the value of _m
    assert(_m > 0); 
    // Check the value of _h
    assert(_h > 0); 
    // Check the value of _dx
    assert(_dx > 0);
    // Check the value of _dy
    assert(_dy > 0);
    // Check the value of _dt
    assert(_dt > 0);
    // Check the real part of the Psi matrix
    assert(_psi_rPart.n_rows > 0 || _psi_rPart.n_cols > 0);  
    // Check the imaginary part of the Psi matrix
    assert(_psi_iPart.n_rows > 0 || _psi_iPart.n_cols > 0);
    // Check the potential V
    assert(_v.n_rows > 0 || _v.n_cols > 0);

    // Do some calculus at the creation of the object to optimize execution time
    std::complex<double> i(0, 1);
    assert(_scheme != Scheme::FTCS || _scheme != Scheme::BTCS || _scheme != Scheme::CTCS);

    h_factor = i * _dt;
    v_factor = -1.0 / _h;
    p_terms = - (_h / (_m * _dx * _dx)) - (_h / (_m * _dy * _dy));
    cs_x_factor = _h / (2 * _m * _dx * _dx);
    cs_y_factor = _h / (2 * _m * _dy * _dy);
    
    psi_t = arma::cx_mat(psi_t_rPart,psi_t_iPart);
}


/**
 * @brief This public function returns the real part of the computed wave function psi_t
 * @param psi_t Complex matrix of the wave function psi at the time t
 * 
 * @return arma::cx_mat Complex matrix of the wave function psi at the time t
 */
arma::mat Solver::getPsi_rPart()
{
    return arma::real(psi_t); 
}


/**
 * @brief This public function returns the imaginary part of the computed wave function psi_t
 * @param psi_t Complex matrix of the wave function psi at the time t
 * 
 * @return arma::cx_mat Complex matrix of the wave function psi at the time t
 */
arma::mat Solver::getPsi_iPart()
{
    return arma::imag(psi_t);
}


/**
 * @brief This public function stores the computed wave function psi_{t+dt} in psi_t, according to the chosen _scheme.
 * The registered scheme is FTCS, BTCS or CTCS (because we already checked it in the constructor).
 * 
 * @throw std::invalid_argument if the scheme is unknown
 */
void Solver::calcPsi()
{
    switch (scheme)
    {
        case Scheme::FTCS:
            ftcs();
            break;
        case Scheme::BTCS:
            btcs();
            break;
        case Scheme::CTCS:
            ctcs();
            break;
        default: // Should never happen
            std::cerr << "Unknown scheme" << std::endl;
    }
}


/**
 * @brief This private function calculates psi_{t+dt} using the FTCS scheme
 * 
 */
void Solver::ftcs()
{
    // Some values
    int n_rows = psi_t.n_rows, n_cols = psi_t.n_cols; // > 0 thanks to the constructor

    // Horizontal movement
    arma::cx_mat H_x_dx(n_rows, n_cols);
    H_x_dx.cols(1, n_cols - 1) = psi_t.cols(0, n_cols - 2); 
    H_x_dx.cols(0, n_cols - 2) += psi_t.cols(1, n_cols - 1);

    // Vertical movement
    arma::cx_mat H_y_dy(n_rows, n_cols);
    H_y_dy.rows(1, n_rows - 1) = psi_t.rows(0, n_rows - 2);
    H_y_dy.rows(0, n_rows - 2) += psi_t.rows(1, n_rows - 1);

    // psi_{t+dt}
    psi_t = psi_t + h_factor * ((v_factor * v + p_terms) % psi_t + cs_x_factor * H_x_dx + cs_y_factor * H_y_dy);
}


/**
 * @brief This private function calculates psi_{t+dt} using the BTCS scheme
 * 
 */
void Solver::btcs()
{
    // Some values
    int n_rows = psi_t.n_rows, n_cols = psi_t.n_cols; // > 0 thanks to the constructor

    // Initial value
    arma::cx_mat g_n(psi_t);
    arma::cx_mat g_n_1(n_rows, n_cols), H_x_dx(n_rows, n_cols), H_y_dy(n_rows, n_cols);

    // Solving implicit equation
    double norm;

    do {
        // Horizontal movement
        H_x_dx.cols(1, n_cols - 1) = g_n.cols(0, n_cols - 2); 
        H_x_dx.cols(0,0).zeros();
        H_x_dx.cols(0, n_cols - 2) += g_n.cols(1, n_cols - 1);

        // Vertical movement
        H_y_dy.rows(1, n_rows - 1) = g_n.rows(0, n_rows - 2);
        H_y_dy.rows(0,0).zeros();
        H_y_dy.rows(0, n_rows - 2) += g_n.rows(1, n_rows - 1);

        // g^{n+1}
        g_n_1 = psi_t + h_factor * ((v_factor * v + p_terms) % g_n + cs_x_factor * H_x_dx + cs_y_factor * H_y_dy);

        norm = arma::norm(g_n_1 - g_n, "inf");

        g_n = g_n_1;

    } while(norm > 1e-8);

    psi_t = g_n;
}


/**
 * @brief This private function calculates psi_{t+dt} using the CTCS scheme
 * 
 */
void Solver::ctcs()
{
    // Some values
    int n_rows = psi_t.n_rows, n_cols = psi_t.n_cols; // > 0 thanks to the constructor

    // Initial value
    arma::cx_mat g_n(psi_t);
    arma::cx_mat g_n_1(n_rows, n_cols), H_psi_x_dx(n_rows, n_cols), H_psi_y_dy(n_rows, n_cols), H_gn_x_dx(n_rows, n_cols), H_gn_y_dy(n_rows, n_cols);

    // Horizontal movement
    H_psi_x_dx.cols(1, n_cols - 1) = psi_t.cols(0, n_cols - 2); 
    H_psi_x_dx.cols(0, n_cols - 2) += psi_t.cols(1, n_cols - 1);

    // Vertical movement
    H_psi_y_dy.rows(1, n_rows - 1) = psi_t.rows(0, n_rows - 2);
    H_psi_y_dy.rows(0, n_rows - 2) += psi_t.rows(1, n_rows - 1);

    // Solving implicit equation
    double norm;

    do {
        // Horizontal movement
        H_gn_x_dx.cols(1, n_cols - 1) = g_n.cols(0, n_cols - 2); 
        H_gn_x_dx.cols(0,0).zeros();
        H_gn_x_dx.cols(0, n_cols - 2) += g_n.cols(1, n_cols - 1);

        // Vertical movement
        H_gn_y_dy.rows(1, n_rows - 1) = g_n.rows(0, n_rows - 2);
        H_gn_y_dy.rows(0,0).zeros();
        H_gn_y_dy.rows(0, n_rows - 2) += g_n.rows(1, n_rows - 1);

        // g^{n+1}
        g_n_1 = psi_t + h_factor * 0.5 * ((v_factor * v + p_terms) % psi_t + cs_x_factor * H_psi_x_dx + cs_y_factor * H_psi_y_dy + (v_factor * v + p_terms) % g_n + cs_x_factor * H_gn_x_dx + cs_y_factor * H_gn_y_dy);

        norm = arma::norm(g_n_1 - g_n, "inf");

        g_n = g_n_1;
        
    } while(norm > 1e-8);

    psi_t = g_n;
}
