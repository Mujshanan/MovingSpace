"""M3 affine FFD Q4 cantilever benchmark.

This module provides exact affine operator algebra and sampled diagnostics.
It does not claim a rigorous continuous-time output enclosure.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class Q4Operators:
    kx: FloatArray
    ky: FloatArray
    kxy: FloatArray
    mass_ref: FloatArray
    free_dofs: NDArray[np.int64]
    tip_dof_free: int
    load_free: FloatArray


@dataclass(frozen=True)
class AffineCell:
    a_min: float
    a_max: float
    b_min: float
    b_max: float
    j_min: float
    j_max: float
    j_anchor: float
    d_j: float
    d_cx: float
    d_cy: float


def affine_cell(alpha_c: float, beta_c: float,
                r_alpha: float, r_beta: float) -> AffineCell:
    """Exact coefficient extrema for an axis-aligned affine-FFD cell."""
    if r_alpha < 0 or r_beta < 0:
        raise ValueError("cell radii must be nonnegative")
    a0, b0 = 1.0 + alpha_c, 1.0 + beta_c
    amin, amax = a0 - r_alpha, a0 + r_alpha
    bmin, bmax = b0 - r_beta, b0 + r_beta
    if min(amin, bmin) <= 0.0:
        raise ValueError("inadmissible affine FFD cell: nonpositive scale")
    jc = a0 * b0
    jmin, jmax = amin * bmin, amax * bmax
    cx_anchor, cy_anchor = b0 / a0, a0 / b0
    cx_vals = (bmin / amin, bmin / amax,
               bmax / amin, bmax / amax)
    cy_vals = (amin / bmin, amin / bmax,
               amax / bmin, amax / bmax)
    d_j = max(abs(jmin - jc), abs(jmax - jc))
    d_cx = max(abs(x - cx_anchor) for x in cx_vals)
    d_cy = max(abs(y - cy_anchor) for y in cy_vals)
    return AffineCell(amin, amax, bmin, bmax, jmin, jmax,
                      jc, d_j, d_cx, d_cy)


def _shape_q4(xi: float, eta: float) -> Tuple[FloatArray, FloatArray]:
    n = 0.25 * np.array([
        (1-xi)*(1-eta), (1+xi)*(1-eta),
        (1+xi)*(1+eta), (1-xi)*(1+eta)
    ], dtype=float)
    dn = 0.25 * np.array([
        [-(1-eta), (1-eta), (1+eta), -(1+eta)],
        [-(1-xi), -(1+xi), (1+xi), (1-xi)]
    ], dtype=float)
    return n, dn


def assemble_q4(nx: int = 8, ny: int = 2, length: float = 2.0,
                height: float = 0.2, young: float = 2.1e11,
                poisson: float = 0.3, density: float = 7850.0,
                thickness: float = 0.01,
                tip_force: float = -1.0e4) -> Q4Operators:
    """Assemble reference Q4 components for plane stress.

    The decomposition is K(a,b)=(b/a)Kx+(a/b)Ky+Kxy.
    """
    if nx < 1 or ny < 1 or min(length, height, young, density, thickness) <= 0:
        raise ValueError("mesh counts and physical parameters must be positive")
    if not (-1.0 < poisson < 0.5):
        raise ValueError("Poisson ratio outside stable isotropic range")
    nnode = (nx + 1) * (ny + 1)
    ndof = 2 * nnode
    kx = np.zeros((ndof, ndof))
    ky = np.zeros_like(kx)
    kxy = np.zeros_like(kx)
    mass = np.zeros_like(kx)
    dmat = young / (1.0 - poisson**2) * np.array([
        [1.0, poisson, 0.0],
        [poisson, 1.0, 0.0],
        [0.0, 0.0, (1.0-poisson)/2.0]
    ])
    gp = (-1.0/np.sqrt(3.0), 1.0/np.sqrt(3.0))
    dx, dy = length/nx, height/ny
    det_j0 = dx * dy / 4.0

    for ey in range(ny):
        for ex in range(nx):
            nodes = [
                ey*(nx+1)+ex, ey*(nx+1)+ex+1,
                (ey+1)*(nx+1)+ex+1, (ey+1)*(nx+1)+ex
            ]
            dofs = np.array([[2*n, 2*n+1] for n in nodes]).ravel()
            ex_kx = np.zeros((8, 8))
            ex_ky = np.zeros((8, 8))
            ex_kxy = np.zeros((8, 8))
            ex_m = np.zeros((8, 8))
            for xi in gp:
                for eta in gp:
                    n, dn = _shape_q4(xi, eta)
                    grad = np.diag([2.0/dx, 2.0/dy]) @ dn
                    bx = np.zeros((3, 8))
                    by = np.zeros((3, 8))
                    nmat = np.zeros((2, 8))
                    for i in range(4):
                        bx[0, 2*i] = grad[0, i]
                        bx[2, 2*i+1] = grad[0, i]
                        by[1, 2*i+1] = grad[1, i]
                        by[2, 2*i] = grad[1, i]
                        nmat[0, 2*i] = n[i]
                        nmat[1, 2*i+1] = n[i]
                    w = det_j0 * thickness
                    ex_kx += bx.T @ dmat @ bx * w
                    ex_ky += by.T @ dmat @ by * w
                    ex_kxy += (bx.T @ dmat @ by + by.T @ dmat @ bx) * w
                    ex_m += density * (nmat.T @ nmat) * w
            ix = np.ix_(dofs, dofs)
            kx[ix] += ex_kx
            ky[ix] += ex_ky
            kxy[ix] += ex_kxy
            mass[ix] += ex_m

    fixed = []
    for j in range(ny + 1):
        node = j * (nx + 1)
        fixed.extend((2*node, 2*node+1))
    free = np.array([i for i in range(ndof) if i not in set(fixed)],
                    dtype=np.int64)
    tip_node = ny*(nx+1)+nx
    tip_dof = 2*tip_node+1
    tip_free = int(np.flatnonzero(free == tip_dof)[0])
    load = np.zeros(free.size)
    load[tip_free] = tip_force
    return Q4Operators(kx, ky, kxy, mass, free, tip_free, load)


def matrices_at(theta: Tuple[float, float],
                ops: Q4Operators) -> Tuple[FloatArray, FloatArray]:
    alpha, beta = theta
    a, b = 1.0 + alpha, 1.0 + beta
    if min(a, b) <= 0:
        raise ValueError("affine map must preserve orientation")
    mass = (a*b) * ops.mass_ref
    stiff = (b/a)*ops.kx + (a/b)*ops.ky + ops.kxy
    return mass, stiff


def _sym_inv_sqrt(matrix: FloatArray) -> FloatArray:
    vals, vecs = np.linalg.eigh(0.5*(matrix + matrix.T))
    if vals[0] <= 0:
        raise ValueError("anchor matrix is not positive definite")
    return (vecs * (1.0/np.sqrt(vals))) @ vecs.T


def cell_stability_floors(alpha_c: float, beta_c: float,
                          cell: AffineCell, ops: Q4Operators
                          ) -> Dict[str, float]:
    """Cell-wide relative coercivity floors on the free-DOF subspace."""
    free = ops.free_dofs
    ix = np.ix_(free, free)
    mc, kc = matrices_at((alpha_c, beta_c), ops)
    mf, kf = mc[ix], kc[ix]
    kx, ky = ops.kx[ix], ops.ky[ix]
    m_eig_min = float(np.linalg.eigvalsh(mf)[0])
    k_eig_min = float(np.linalg.eigvalsh(kf)[0])
    mstar = (cell.j_min/cell.j_anchor) * m_eig_min
    kinvhalf = _sym_inv_sqrt(kf)
    eta_k = (
        cell.d_cx * np.linalg.norm(kinvhalf @ kx @ kinvhalf, 2)
        + cell.d_cy * np.linalg.norm(kinvhalf @ ky @ kinvhalf, 2)
    )
    kstar = (1.0-eta_k)*k_eig_min if eta_k < 1.0 else 0.0
    return {
        "m_anchor_min_eig": m_eig_min,
        "k_anchor_min_eig": k_eig_min,
        "eta_k": float(eta_k),
        "m_star": float(mstar),
        "k_star": float(kstar),
        "stability_certified": bool(mstar > 0.0 and eta_k < 1.0)
    }


def newmark_average_acceleration(mass: FloatArray, stiff: FloatArray,
                                force_vector: FloatArray, dt: float,
                                nsteps: int, rayleigh_mass: float = 0.0,
                                rayleigh_stiffness: float = 1.0e-5,
                                frequency: float = 8.0
                                ) -> Tuple[FloatArray, FloatArray,
                                           FloatArray, FloatArray]:
    """Linear Newmark-beta (beta=1/4, gamma=1/2) on free DOFs."""
    if dt <= 0 or nsteps < 1:
        raise ValueError("dt must be positive and nsteps >= 1")
    free = np.arange(force_vector.size)
    cmat = rayleigh_mass*mass + rayleigh_stiffness*stiff
    beta, gamma = 0.25, 0.5
    q = np.zeros((free.size, nsteps+1))
    v = np.zeros_like(q)
    acc = np.zeros_like(q)
    keff = mass + gamma*dt*cmat + beta*dt*dt*stiff
    for k in range(nsteps):
        t = (k+1)*dt
        fnext = force_vector*np.sin(2.0*np.pi*frequency*t)
        qpred = q[:, k] + dt*v[:, k] + dt*dt*(0.5-beta)*acc[:, k]
        vpred = v[:, k] + dt*(1.0-gamma)*acc[:, k]
        rhs = fnext - cmat @ vpred - stiff @ qpred
        acc[:, k+1] = np.linalg.solve(keff, rhs)
        q[:, k+1] = qpred + beta*dt*dt*acc[:, k+1]
        v[:, k+1] = vpred + gamma*dt*acc[:, k+1]
    return q, v, acc, cmat


def frozen_anchor_residual_envelope(
    alpha_c: float, beta_c: float, cell: AffineCell,
    ops: Q4Operators, q: FloatArray, v: FloatArray, acc: FloatArray,
    times: FloatArray, rayleigh_mass: float = 0.0,
    rayleigh_stiffness: float = 1.0e-5,
    frequency: float = 8.0
) -> Dict[str, FloatArray]:
    """Pointwise cell-wide residual envelope at supplied time nodes.

    The anchor trajectory is fixed. The load vector is parameter-independent.
    Time-node evaluation does not establish a continuous-time envelope.
    """
    free = ops.free_dofs
    ix = np.ix_(free, free)
    mc, kc = matrices_at((alpha_c, beta_c), ops)
    mf, kf = mc[ix], kc[ix]
    kx, ky, mr = ops.kx[ix], ops.ky[ix], ops.mass_ref[ix]
    cc = rayleigh_mass*mf + rayleigh_stiffness*kf
    rc = np.empty(times.size)
    envelope = np.empty(times.size)
    for i, t in enumerate(times):
        force = ops.load_free*np.sin(2.0*np.pi*frequency*t)
        rc_vec = force - mf@acc[:, i] - cc@v[:, i] - kf@q[:, i]
        rc[i] = np.linalg.norm(rc_vec)
        envelope[i] = (
            rc[i]
            + cell.d_j*np.linalg.norm(mr@acc[:, i])
            + rayleigh_mass*cell.d_j*np.linalg.norm(mr@v[:, i])
            + rayleigh_stiffness*(
                cell.d_cx*np.linalg.norm(kx@v[:, i])
                + cell.d_cy*np.linalg.norm(ky@v[:, i])
            )
            + cell.d_cx*np.linalg.norm(kx@q[:, i])
            + cell.d_cy*np.linalg.norm(ky@q[:, i])
        )
    return {"anchor_residual_norm": rc, "residual_envelope": envelope}


def sampled_energy_output_bound(times: FloatArray, residual_envelope: FloatArray,
                                m_star: float, k_star: float,
                                output_norm: float = 1.0) -> float:
    """Sampled energy-bound diagnostic; not a continuous-time proof."""
    if m_star <= 0 or k_star <= 0:
        return float("inf")
    integral = float(np.sum(0.5*(residual_envelope[1:] + residual_envelope[:-1])\n                           * np.diff(times)))
    return output_norm * integral / np.sqrt(m_star*k_star)



def assemble_q4_direct_stiffness(theta: Tuple[float, float],
                                 nx: int = 8, ny: int = 2,
                                 length: float = 2.0, height: float = 0.2,
                                 young: float = 2.1e11, poisson: float = 0.3,
                                 thickness: float = 0.01) -> FloatArray:
    """Independent direct physical-gradient assembly for decomposition checks."""
    alpha, beta = theta
    a, b = 1.0+alpha, 1.0+beta
    if min(a, b) <= 0:
        raise ValueError("affine map must preserve orientation")
    nnode = (nx+1)*(ny+1)
    ndof = 2*nnode
    stiff = np.zeros((ndof, ndof))
    dmat = young/(1.0-poisson**2)*np.array([
        [1.0, poisson, 0.0],
        [poisson, 1.0, 0.0],
        [0.0, 0.0, (1.0-poisson)/2.0]
    ])
    gp = (-1.0/np.sqrt(3.0), 1.0/np.sqrt(3.0))
    dx, dy = length/nx, height/ny
    det_j0 = dx*dy/4.0
    for ey in range(ny):
        for ex in range(nx):
            nodes = [
                ey*(nx+1)+ex, ey*(nx+1)+ex+1,
                (ey+1)*(nx+1)+ex+1, (ey+1)*(nx+1)+ex
            ]
            dofs = np.array([[2*n, 2*n+1] for n in nodes]).ravel()
            ke = np.zeros((8, 8))
            for xi in gp:
                for eta in gp:
                    _, dn = _shape_q4(xi, eta)
                    grad_ref = np.diag([2.0/dx, 2.0/dy]) @ dn
                    grad_phys = np.diag([1.0/a, 1.0/b]) @ grad_ref
                    bmat = np.zeros((3, 8))
                    for i in range(4):
                        bmat[0, 2*i] = grad_phys[0, i]
                        bmat[1, 2*i+1] = grad_phys[1, i]
                        bmat[2, 2*i] = grad_phys[1, i]
                        bmat[2, 2*i+1] = grad_phys[0, i]
                    ke += bmat.T @ dmat @ bmat * (a*b*det_j0*thickness)
            stiff[np.ix_(dofs, dofs)] += ke
    return stiff
