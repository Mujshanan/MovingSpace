"""Independent SymPy audit of the manufactured-field identities."""
import sympy as sp


def run_symbolic_audit():
    x,y,t,alpha,nu,c=sp.symbols("x y t alpha nu c",positive=True,real=True)
    pi=sp.pi
    psi0=alpha*sp.sin(pi*x)**2*sp.sin(pi*y)**2
    U=sp.Matrix([sp.diff(psi0,y),-sp.diff(psi0,x)])
    div_u=sp.simplify(sp.diff(U[0],x)+sp.diff(U[1],y))
    boundary=[sp.simplify(expr.subs(var,value))
              for expr in U for var in (x,y) for value in (0,1)]
    lap_u=sp.Matrix([sp.diff(U[i],x,2)+sp.diff(U[i],y,2) for i in range(2)])
    P=-U-nu*lap_u
    grad_u=sp.Matrix([[sp.diff(U[i],x),sp.diff(U[i],y)] for i in range(2)])
    C=sp.Matrix([sum(U[j]*sp.diff(U[i],(x,y)[j]) for j in range(2))
                 for i in range(2)])
    integrate=lambda expr:sp.integrate(sp.expand(expr),(x,0,1),(y,0,1))
    p2=sp.simplify(integrate(sum(P[i]**2 for i in range(2))))
    c2=sp.simplify(integrate(sum(C[i]**2 for i in range(2))))
    pc=sp.simplify(integrate(sum(P[i]*C[i] for i in range(2))))
    grad2=sp.simplify(integrate(sum(grad_u[i,j]**2 for i in range(2) for j in range(2))))
    u2=sp.simplify(integrate(sum(U[i]**2 for i in range(2))))
    expected={"P2":pi**2*alpha**2*(96*pi**4*nu**2-32*pi**2*nu+3)/8,
              "C2":15*pi**6*alpha**4/32,"PC":0,
              "grad2":2*pi**4*alpha**2,"U2":3*pi**2*alpha**2/8}
    actual={"P2":p2,"C2":c2,"PC":pc,"grad2":grad2,"U2":u2}
    checks={k:sp.simplify(actual[k]-expected[k]) for k in expected}

    et=sp.exp(-t)
    u_t=-et*U
    conv=et**2*C
    lap_u_t=et*lap_u
    forcing=u_t+conv-nu*lap_u_t
    uhat=c*et*U
    uhat_t=-uhat
    uhat_conv=c**2*et**2*C
    uhat_lap=c*et*lap_u
    residual=uhat_t+uhat_conv-nu*uhat_lap-forcing
    expected_residual=(c-1)*et*P+(c**2-1)*et**2*C
    residual_checks=[sp.simplify(residual[i]-expected_residual[i]) for i in range(2)]
    return {"divergence":div_u,"boundary_values":boundary,
            "identity_differences":checks,
            "residual_scaling_differences":residual_checks}
