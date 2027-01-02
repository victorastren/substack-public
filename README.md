# Article Code Collections (Substack)

Welcome! This repository hosts standalone Python implementations, datasets, precomputed numerical outputs, unit tests, and visualization scripts supporting articles published on Substack.

## 📁 Repository Projects

Each folder inside this repository corresponds to an individual article:

### [How Long to Fall to the Sun's Center?](time_to_reach_the_sun_center/)
Analytical gravitational free-fall models, BS2005-OP standard solar model numerical integration, energy-conservation verification, and scientific visualization suite:
- Dimensional analysis & nominal IAU 2015 solar scales ($\tau_\odot \simeq 26.55\;\mathrm{min}$, $g_\odot \simeq 274.2\;\mathrm{m\,s^{-2}}$, $v_\odot \simeq 437\;\mathrm{km\,s^{-1}}$)
- Closed-form & parametric trajectories across constant gravity ($37.54\;\mathrm{min}$), point mass ($29.49\;\mathrm{min}$), and homogeneous sphere ($41.70\;\mathrm{min}$)
- 1,268-zone BS2005-OP solar interior mass & density profiles ($89\%$ of $M_\odot$ within $0.5\,R_\odot$; central density $\approx 153\;\mathrm{g\,cm^{-3}}$)
- High-order Runge–Kutta (`DOP853`) radial integration ($t_{\mathrm{solar}} \simeq 30.65\;\mathrm{min}$, $v_{\mathrm{center}} \simeq 1,239\;\mathrm{km\,s^{-1}}$, peak gravity $8.6\,g_\odot$ at $0.166\,R_\odot$)
- Independent regularized mechanical-energy quadrature cross-check ($\Delta u_0 / u_0 \simeq 6.70 \times 10^{-11}$) & five-scheme interpolation sensitivity analysis (spread $< 0.004\;\mathrm{s}$)
- Substack-themed Table 1 summary graphic (`code/generate_table_1.py`)

For setup, execution, and unit tests, please refer to the project [README](time_to_reach_the_sun_center/README.md).

### [Why Are the Two Sides of the Moon So Different?](mystery_of_two_sides_of_the_moon/)
Planetary remote-sensing synthesis, spherical-harmonic GRAIL crustal modeling, lunar magma ocean and volcanism physics, and Blue Ghost / Apollo heat-budget analysis:
- Global near-side vs. far-side orthographic maps from LROC WAC imagery ($\sim 20\times$ larger near-side mare basalt coverage) and LOLA laser altimetry ($1,737.4\;\mathrm{km}$ reference sphere, South Pole-Aitken basin)
- $4\pi$ geodesy-normalized spherical-harmonic synthesis ($\ell_{\max} = 600$, $0.25^\circ$ grid) of the GRAIL crustal thickness model ($40.0\;\mathrm{km}$ global mean; $\sim 30\;\mathrm{km}$ in Oceanus Procellarum vs. $\sim 70\;\mathrm{km}$ in far-side highlands) and Lunar Prospector $0.5^\circ$ thorium abundance ($5\text{–}12\;\mathrm{ppm}$ around Mare Imbrium vs. $< 2\;\mathrm{ppm}$ in highlands)
- Lunar magma ocean fractional crystallization ($\sim 4.5\text{–}4.43\;\mathrm{Ga}$), anorthositic plagioclase flotation, subcrustal KREEP residual enrichment, and incompatible-element concentration $C_{\mathrm{liquid}} / C_0 = 1 / (1 - f)$
- Asymmetric volcanism mechanisms: hydrostatic magma negative-buoyancy pressure deficit $\Delta P_b = (\rho_{\mathrm{magma}} - \rho_{\mathrm{crust}}) g h$ ($9.72\;\mathrm{MPa}$ at $30\;\mathrm{km}$ vs. $22.68\;\mathrm{MPa}$ at $70\;\mathrm{km}$), radiogenic heating & KREEP solidus depression ($T > T_{\mathrm{solidus}}$), and South Pole-Aitken impact-induced mantle redistribution
- Subsurface Fourier thermal conduction ($q = k\,dT/dz$), complete 9-depth Mare Crisium **LISTER** regolith thermal profiles from Blue Ghost ($14 \pm 2\;\mathrm{mW\,m^{-2}}$) alongside Apollo 15 ($21 \pm 3\;\mathrm{mW\,m^{-2}}$) & Apollo 17 ($16 \pm 2\;\mathrm{mW\,m^{-2}}$), and crustal-mantle heat-budget decomposition ($q = q_m + \int_0^h A(z)\,dz$) quantifying hidden subcrustal radioactive enrichment

For setup, execution, and unit tests, please refer to the project [README](mystery_of_two_sides_of_the_moon/README.md).

### [The 1922 Solar Eclipse: A More Precise Test of General Relativity](1922_solar_eclipse_expedition/)
Gravitational starlight-deflection calculations, astrometric experimental schematics, historical measurement comparisons, and scientific visualization suite for the 1922 Lick Observatory expedition to Wallal, Western Australia:
- Light-deflection geometry ($\delta\theta = 4GM_\odot / (c^2 R_\odot) \approx 1.75''$) and theoretical comparison between Einstein's 1911 / Newtonian treatment ($0.83''$ with 1911 parameters; $\approx 0.87''$ modern) and general relativity (1915)
- Wallal astrometric experimental design pairing May 1922 Tahiti reference plates, totality exposures, and an auxiliary check field $>90^\circ$ from the Sun
- Technical reconstruction of the twin 15-foot Einstein cameras and differential intermediate-plate reduction schematic ($2^\circ$ outer reference boundary)
- Empirical result comparison: Campbell & Trumpler (1923) 15-foot result ($1.72'' \pm 0.11''$) and Trumpler (1928) combined result ($1.75'' \pm 0.09''$) alongside 1919 Príncipe and Sobral measurements

For setup, execution, and unit tests, please refer to the project [README](1922_solar_eclipse_expedition/README.md).

### [The Golden Age of Black Hole Physics (1963–1974)](the_golden_age_of_black_hole_physics/)
Relativistic black-hole geometry, geodesic integration, quasinormal ringdown, rotational energy extraction, and thermodynamic visualizations supporting the technical article on the golden age of black-hole physics:
- Oppenheimer–Snyder (1939) collapse ($R_0 = 3r_s$, proper time vs. Schwarzschild coordinate time) and Lense–Thirring frame dragging ($\Omega_{\mathrm{LT}} \propto r^{-3}$)
- Petrov Type I vs. Type D algebraic specialness, Goldberg–Sachs shear-free twisting null congruences, Boyer–Lindquist coordinate deformation, and Kerr spacetime anatomy ($r_+$, $r_-$, $r_e(\theta)$, ring singularity)
- 3D bound timelike geodesics via `KerrGeoPy` (planar Schwarzschild rosette vs. prograde Kerr nodal precession at $a/m = 0.8$) and $(\ell=2, m=2, n=0)$ Kerr quasinormal ringdown
- Penrose process 4-momentum splitting inside the ergosphere ($E_0 = E_1 + E_2$, $E_1 < 0$, $E_2 > E_0$) and Christodoulou irreducible mass
- Hawking's classical area theorem ($dA/dt \ge 0$, $A_f \ge A_1 + A_2$), Bekenstein's generalized second law animation, and Hawking thermal emission modulated by greybody factors

For setup, execution, and unit tests, please refer to the project [README](the_golden_age_of_black_hole_physics/README.md).

### [Fisher Information and Parameter Uncertainty in Nonlinear Models](fisher_information_parameter_uncertainty/)
Nonlinear logistic growth modeling, Jacobian sensitivity diagnostics, Fisher information eigenanalysis, confidence ellipses, and out-of-sample forecast validation using quarterly paid-subscriber counts:
- Quarterly paid-subscriber time series (Q1 2020–Q3 2026) and logistic growth model fitting ($N(t; K, r, t_0)$) via nonlinear least squares
- Parameter degeneracy and near-linear dependence in the $8 \times 3$ scaled Jacobian matrix across fixed saturation levels ($K = 4, 10, 50\;\mathrm{million}$)
- Fisher information matrix ($\mathbf{F} = \mathbf{J}^\top \mathbf{J} / \sigma^2$), eigenvalue spectra, spectral condition numbers, and 68% / 95% confidence ellipses
- Multi-window identifiability evolution (2020–2025), delta-method forecast uncertainty bands through 2030, and out-of-sample evaluation against Q1–Q3 2026 actuals

For setup, execution, and unit tests, please refer to the project [README](fisher_information_parameter_uncertainty/README.md).

### [What Is the Fastest Way to Cross a River?](fastest_way_to_cross_a_river/)
Analytical, variational, optimal-control, and Newtonian point-mass boat-dynamics models evaluated against October 2010 ADCP measurements on the Rhône at Pyrimont:
- Still-water and uniform-current baselines, constant-heading optimality via Jensen's inequality, and analytical Beta-family shear profiles across dimensionless current strengths $\beta = U/V$
- Calculus-of-variations heading optimization, bank-assisted upstream travel for $\beta > 1$, and Pontryagin's maximum principle / Zermelo's navigation equation in transverse and vortical 2D currents
- Direct collocation dynamic boat model incorporating translational inertia and quadratic hydrodynamic drag against kinematic reference trajectories
- Empirical evaluation across 12 Pyrimont configurations (sections PY13 and PY17, 6 discharge conditions from $117.9$ to $432.8\;\mathrm{m^3\,s^{-1}}$) using 28 curated precomputed outputs and 14 figure-generation scripts

For setup, execution, and unit tests, please refer to the project [README](fastest_way_to_cross_a_river/README.md).

### [From Newton to Hamilton: The Road to Modern Dynamics](the_road_to_modern_dynamics/)
Analytical mechanics visualizations, portrait composites, historical timeline, and numerical verification suite tracing the evolution from Newtonian forces to Lagrangian and Hamiltonian dynamics:
- Pendulum transition from constrained Cartesian coordinates $(x, y)$ with unknown tension to a single generalized coordinate $\theta$, and generalized-coordinate taxonomy across simple pendulum, double pendulum, and bead on a curved track
- Lagrangian vs. Hamiltonian comparison contrasting $n$ second-order Euler–Lagrange equations on $TQ$ with $2n$ first-order canonical equations on phase space $T^*Q$ via the Legendre transformation
- Nonlinear pendulum phase portrait illustrating libration orbits, continuous rotation, stable center, unstable saddles, and the homoclinic separatrix ($E = 2mgl$)
- Archival portrait composites (Euler, d’Alembert, Lagrange; Hamilton, Jacobi) and milestone timeline from Newton (1687) to Poincaré (1890)

For setup, execution, and unit tests, please refer to the project [README](the_road_to_modern_dynamics/README.md).

### [From Poincaré to Chaos: The Road to Modern Dynamics II](the_road_to_modern_dynamics_2/)
Qualitative dynamical-systems visualizations, CRTBP equilibrium analysis, Poincaré return maps, double-pendulum simulations, historical portraits, and timeline supporting Part II of *The Road to Modern Dynamics*:
- Planar equilibrium classification (nodes, saddles, foci) and the Poincaré–Bendixson theorem restricting bounded autonomous planar $\omega$-limit sets
- Circular restricted three-body problem (CRTBP) equilibria ($L_1$–$L_5$), Jacobi integral conservation, Poincaré return maps, Floquet stability multipliers, and homoclinic tangles
- Conservative double pendulum Euler–Lagrange equations, energy-dependent Poincaré sections with period-3 resonance islands, elliptic/hyperbolic periodic points, and a 3-panel regularity/chaos/sensitivity animation (`.gif`/`.mp4`/`.png`)
- Poincaré–Birkhoff twist theorem, archival portraits (Poincaré, Bendixson, Floquet, Birkhoff), and historical timeline (1881–1967)

For setup, execution, and unit tests, please refer to the project [README](the_road_to_modern_dynamics_2/README.md).

### [Dynamical Systems: From Equations to Geometry](dynamical_systems_interpreting_motion/)
Phase-plane geometry, local Jacobian stability classification, dissipation, and Poincaré return-map visualizations built around the nonlinear pendulum:
- Conceptual state-space transition mapping physical pendulum coordinates $(\theta, \omega)$ to a vector field $(\dot{\theta}, \dot{\omega})$ in phase space
- Nonlinear pendulum phase portrait illustrating constant-energy contours separating libration, separatrix, and continuous rotation regimes
- Local stability classification of 2D fixed points (stable node, saddle, linearized center, stable spiral) via Jacobian eigenvalues
- Conservative vs. weakly damped pendulum phase portraits and discrete Poincaré return-map schematic

For setup, execution, and unit tests, please refer to the project [README](dynamical_systems_interpreting_motion/README.md).

### [Is the Solar System Really Stable? Lagrange and Laplace’s Discovery](beyond_kepler_solar_system_stability/)
Perturbation-theory schematics, orbital-averaging diagrams, secular normal-mode visualizations, and Jupiter–Saturn commensurability infographics supporting the historical and mathematical study of Solar System stability:
- Instantaneous osculating orbits, two-timescale separation, disturbing-function geometry, and pipeline from perturbation potential to orbital-element evolution
- Secular orbital averaging, Solar System timescale hierarchy, eccentricity vector $(k, h)$ plane geometry, and coupled two-planet secular normal modes
- Jupiter–Saturn 5:2 Great Inequality near-commensurability and comparison of bounded, resonant, and chaotic long-term orbital evolution regimes

For setup, execution, and unit tests, please refer to the project [README](beyond_kepler_solar_system_stability/README.md).

### [Order and Chaos: The Road to Modern Dynamics III](the_road_to_modern_dynamics_3/)
Modern dynamical-systems simulations, KAM theory visualizations, Lorenz attractor animations, and long-term Solar System La2010 orbital integrations supporting Part III of *The Road to Modern Dynamics*:
- Smale horseshoe stretching/folding iterations, symbolic dynamics, period-two orbits, and homoclinic-tangle-to-horseshoe geometry
- Periodically forced pendulum separatrix breaking into homoclinic chaos alongside invariant-torus winding and KAM Poincaré sections
- Rayleigh–Bénard thermal convection to the Lorenz equations, strange attractor geometry, and sensitive dependence animations (`.gif`/`.mp4`/`.png`)
- Secular planetary evolution, Earth–Mars secular resonance, Laskar & Gastineau (2010) 5 Gyr orbital divergence (`La2010a–d` datasets), and historical timeline (1890–2009)

For setup, execution, and unit tests, please refer to the project [README](the_road_to_modern_dynamics_3/README.md).

### [From Quantum Fluctuations to Galaxies and the Cosmic Web](from_primordial_fluctuations_to_cosmic_web/)
Cosmological perturbation theory, inflation, Planck CMB acoustic oscillations, linear matter power spectra, Zel’dovich anisotropic collapse, and dark-energy growth-suppression visualizations:
- Static-gas Jeans instability dispersion relation, expanding comoving coordinates, Friedmann spatial curvature, and particle-horizon / Hubble-radius scaling
- Inflationary stretching of quantum fluctuations, horizon crossing, and scale-invariant ($n_s = 1$) vs. tilted Planck ($n_s \approx 0.965$) primordial power spectra
- Photon–baryon acoustic oscillations with Planck R3.01 CMB power-spectrum data, CDM vs. baryon perturbation evolution, and matter transfer function $T(k)$ / power spectrum $P(k)$
- Anisotropic gravitational collapse (sheets, filaments, halos), $\Omega_m(a)$ / $\Omega_\Lambda(a)$ dark-energy suppression of linear structure growth, and five historical cosmology timelines

For setup, execution, and unit tests, please refer to the project [README](from_primordial_fluctuations_to_cosmic_web/README.md).

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

