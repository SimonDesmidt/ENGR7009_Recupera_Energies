import { useMemo, useState } from "react";
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ReferenceLine } from "recharts";
import "./SavingsSimulator.css";

const MODEL = {
  recoverable: 0.75,
  boilerEfficiency: 0.88,
  parasiticFraction: 0.02,
  electricityPrice: 0.18,
  emissionFactor: 0.202,
  maintenanceFraction: 0.02,
  markup: 0.40,
  lifeYears: 15,
  discountRate: 0.08,
  financeRate: 0.08,
  financeYears: 5,
  profiles: {
    Small: { description: "Small bakery / plastics", compressors: 1, power: 37, load: 0.65, hours: 4500, heatUse: 0.70, gasUse: 1000, economiser: 0.05, costs: [14000, 18000, 8000, 8000, 3000], grant: 0.45, gas: { Low: 0.061, Base: 0.080, High: 0.085 } },
    Typical: { description: "Medium food & drink plant", compressors: 2, power: 75, load: 0.70, hours: 6000, heatUse: 0.80, gasUse: 3000, economiser: 0.06, costs: [30000, 40000, 20000, 15000, 5000], grant: 0.35, gas: { Low: 0.052, Base: 0.063, High: 0.069 } },
    Large: { description: "Large dairy / brewery", compressors: 4, power: 110, load: 0.75, hours: 7500, heatUse: 0.85, gasUse: 8000, economiser: 0.06, costs: [70000, 80000, 45000, 25000, 8000], grant: 0.25, gas: { Low: 0.052, Base: 0.063, High: 0.069 } }
  }
};

const euro = (value) => new Intl.NumberFormat("en-IE", { style: "currency", currency: "EUR", maximumFractionDigits: 0 }).format(value);
const decimal = (value, digits = 1) => new Intl.NumberFormat("en-IE", { maximumFractionDigits: digits }).format(value);
const percent = (value) => `${decimal(value * 100, 1)}%`;

function Input({ label, value, onChange, min, max, step = 1, unit = "", note }) {
  return <div className="slider-field"><div className="slider-head"><label>{label}</label><strong>{decimal(value, 3)} {unit}</strong></div><input aria-label={label} type="range" value={value} min={min} max={max} step={step} onChange={(event) => onChange(Number(event.target.value))} />{note && <small>{note}</small>}</div>;
}

function Metric({ label, value, note, accent = false }) {
  return <div className={`stat${accent ? " accent" : ""}`}><span>{label}</span><strong>{value}</strong><small>{note}</small></div>;
}

export default function SavingsSimulator() {
  const [size, setSize] = useState("Typical");
  const [scenario, setScenario] = useState("Base");
  const [grantEnabled, setGrantEnabled] = useState(false);
  const [mode, setMode] = useState("simple");
  const [overrides, setOverrides] = useState({});
  const [financeYears, setFinanceYears] = useState(MODEL.financeYears);
  const [financeRate, setFinanceRate] = useState(MODEL.financeRate * 100);
  const base = MODEL.profiles[size];
  const v = (key) => overrides[key] ?? base[key];
  const change = (key) => (value) => setOverrides((old) => ({ ...old, [key]: value }));
  const selectSize = (next) => { setSize(next); setOverrides({}); };
  const reset = () => { setSize("Typical"); setScenario("Base"); setGrantEnabled(false); setMode("simple"); setOverrides({}); setFinanceYears(MODEL.financeYears); setFinanceRate(MODEL.financeRate * 100); };
  const result = useMemo(() => {
    const compressorElectricity = v("compressors") * v("power") * v("load") * v("hours") / 1000;
    const usefulCompressorHeat = compressorElectricity * MODEL.recoverable * v("heatUse");
    const compressorGasAvoided = usefulCompressorHeat / MODEL.boilerEfficiency;
    const economiserGasAvoided = v("gasUse") * v("economiser");
    const gasAvoided = compressorGasAvoided + economiserGasAvoided;
    const usefulHeat = gasAvoided * MODEL.boilerEfficiency;
    const grossSavings = gasAvoided * 1000 * base.gas[scenario];
    const electricityCost = usefulHeat * 1000 * MODEL.parasiticFraction * MODEL.electricityPrice;
    const projectCost = base.costs.reduce((sum, cost) => sum + cost, 0);
    const salePrice = projectCost * (1 + MODEL.markup);
    const maintenance = salePrice * MODEL.maintenanceFraction;
    const annualSavings = grossSavings - electricityCost - maintenance;
    const grant = grantEnabled ? salePrice * base.grant : 0;
    const investment = salePrice - grant;
    const payback = annualSavings > 0 ? investment / annualSavings : null;
    const emissions = gasAvoided * MODEL.emissionFactor;
    const discountAnnuity = (1 - Math.pow(1 + MODEL.discountRate, -MODEL.lifeYears)) / MODEL.discountRate;
    const discountedValue = annualSavings * discountAnnuity - investment;
    const monthlyRate = financeRate / 1200;
    const paymentCount = financeYears * 12;
    const payment = monthlyRate === 0 ? investment / paymentCount : investment * monthlyRate / (1 - Math.pow(1 + monthlyRate, -paymentCount));
    const monthlyBenefit = annualSavings / 12 - payment;
    const chartData = Array.from({ length: MODEL.lifeYears + 1 }, (_, year) => ({ year, Purchase: -investment + annualSavings * year, Financing: annualSavings * year - payment * 12 * Math.min(year, financeYears) }));
    return { compressorElectricity, usefulCompressorHeat, compressorGasAvoided, economiserGasAvoided, gasAvoided, usefulHeat, grossSavings, electricityCost, projectCost, salePrice, maintenance, annualSavings, grant, investment, payback, emissions, discountedValue, payment, monthlyBenefit, chartData };
  }, [size, scenario, grantEnabled, overrides, financeYears, financeRate]);
  return <section className="section simulator" id="simulator">
    <div className="sim-header"><span className="eyebrow">INTERACTIVE CALCULATOR</span><h2>How much could you save on waste heat?</h2><p>Estimate your heat-recovery savings!</p></div>
    <div className="mode-switch" role="group" aria-label="Calculator mode"><button type="button" className={mode === "simple" ? "selected" : ""} onClick={() => setMode("simple")}>Quick estimate</button><button type="button" className={mode === "advanced" ? "selected" : ""} onClick={() => setMode("advanced")}>Engineering assumptions</button><button type="button" className="reset-btn" onClick={reset}>Reset values</button></div>
    <div className="sim-layout"><div className="sim-inputs">
      <h3>Customer profile</h3><div className="preset-field"><label>Installation size</label><div className="preset-buttons">{Object.entries(MODEL.profiles).map(([key, profile]) => <button key={key} type="button" className={`preset-button${size === key ? " selected" : ""}`} onClick={() => selectSize(key)}><strong>{key === "Typical" ? "Medium" : key}</strong><small>{profile.compressors} compressor{profile.compressors > 1 ? "s" : ""}</small></button>)}</div></div><p className="preset-note">{base.description}. Profile values are editable in engineering mode.</p>
      <div className="preset-field"><label>Gas-price scenario</label><div className="preset-buttons">{Object.entries(base.gas).map(([key, value]) => <button key={key} type="button" className={`preset-button${scenario === key ? " selected" : ""}`} onClick={() => setScenario(key)}><strong>{key}</strong><small>€{value.toFixed(3)}/kWh</small></button>)}</div></div>
      <div className="sim-toggle"><label><input type="checkbox" checked={grantEnabled} onChange={(event) => setGrantEnabled(event.target.checked)} /> Include grant ({percent(base.grant)})</label><small>Workbook grant assumptions relate to German BAFA-type support; eligibility is not established and is not applicable automatically in every country.</small></div>
      {mode === "advanced" && <><h3>Compressor and site assumptions</h3><Input label="Number of screw compressors" value={v("compressors")} onChange={change("compressors")} min={1} max={20} /><Input label="Rated power per compressor" value={v("power")} onChange={change("power")} min={10} max={300} step={1} unit="kW" /><Input label="Average load factor" value={v("load") * 100} onChange={(value) => change("load")(value / 100)} min={10} max={100} unit="%" /><Input label="Annual operating hours" value={v("hours")} onChange={change("hours")} min={500} max={8760} step={50} unit="h" /><Input label="Share of recovered heat used" value={v("heatUse") * 100} onChange={(value) => change("heatUse")(value / 100)} min={0} max={100} unit="%" /><Input label="Annual boiler gas consumption" value={v("gasUse")} onChange={change("gasUse")} min={0} max={30000} step={100} unit="MWh" /><Input label="Exhaust economiser fuel saving" value={v("economiser") * 100} onChange={(value) => change("economiser")(value / 100)} min={0} max={15} step={0.5} unit="%" /><div className="simple-estimates"><strong>Workbook constants</strong><span>Recoverable compressor heat: {percent(MODEL.recoverable)} of electrical input</span><span>Boiler efficiency: {percent(MODEL.boilerEfficiency)}</span><span>Parasitic electricity: {percent(MODEL.parasiticFraction)} of useful heat</span><span>Electricity price: €{MODEL.electricityPrice.toFixed(2)}/kWh</span><span>Maintenance: {percent(MODEL.maintenanceFraction)} of selling price/year</span></div></>}
      <h3>Financing illustration</h3><Input label="Repayment term" value={financeYears} onChange={setFinanceYears} min={1} max={15} unit="years" /><Input label="Annual financing interest rate" value={financeRate} onChange={setFinanceRate} min={0} max={16} step={0.5} unit="%" /><p className="preset-note">Financing is an optional illustration, not a lender quote. The workbook's 8% client discount rate is used separately for discounted returns.</p>
    </div><div className="sim-results"><h3>Estimated annual performance</h3><div className="stat-grid">
      <Metric label="Net annual savings" value={euro(result.annualSavings)} accent />
      <Metric label="Payback time" value={result.payback === null ? "Not achieved" : `${decimal(result.payback, 2)} years`} accent />
      <Metric label="Monthly benefit during financing" value={euro(result.monthlyBenefit)} note="Annual net savings / 12 minus financing payment" accent />
      <Metric label="Monthly finance payment" value={euro(result.payment)} note="Amortising financing on net client investment" />
      <Metric label="Client investment" value={euro(result.investment)} note="Installed price minus selected grant" />
      <Metric label="Annual electricity cost (Parasitic power for pumps and controls)" value={euro(result.electricityCost)} />
      <Metric label="Natural gas avoided" value={`${decimal(result.gasAvoided)} MWh`} />
      <Metric label="CO₂ avoided" value={`${decimal(result.emissions)} t/year`} />
      <Metric label="Gross annual gas savings" value={euro(result.grossSavings)} />
      <Metric label="Annual maintenance" value={euro(result.maintenance)} note="2% of installed selling price" />
    </div>{result.annualSavings <= 0 && <p className="sim-warning">Under these assumptions, operating costs exceed the annual energy savings. Simple payback is not achieved.</p>}{result.monthlyBenefit < 0 && <p className="sim-warning">The financing payment exceeds monthly net savings during the repayment term.</p>}
    <div className="chart-wrap"><h3>Cumulative client cash position (€)</h3><ResponsiveContainer width="100%" height={320}><LineChart data={result.chartData} margin={{ top: 8, right: 12, left: 10, bottom: 10 }}><CartesianGrid strokeDasharray="3 3" /><XAxis dataKey="year" label={{ value: "Years", position: "insideBottom", offset: -5 }} /><YAxis width={72} tickFormatter={(value) => `${decimal(value / 1000, 0)}k`} /><Tooltip formatter={(value) => euro(value)} labelFormatter={(year) => `Year ${year}`} /><Legend verticalAlign="top" /><ReferenceLine y={0} stroke="#526C7D" /><Line type="linear" name="Outright purchase" dataKey="Purchase" stroke="#38B6D8" strokeWidth={3} dot={false} /><Line type="linear" name="Financing" dataKey="Financing" stroke="#176A96" strokeWidth={3} dot={false} /></LineChart></ResponsiveContainer></div>
    <div className="assumptions"><h3>Model methodology and limitations</h3><p>Calculated directly from the formulas in Value Calculations.xlsx (Data and Client Value). Compressor electricity (MWh) = number × rated kW × load factor × annual hours / 1,000. Useful compressor heat = compressor electricity × 75% × on-site heat utilisation. Compressor gas avoided = useful compressor heat / 88% boiler efficiency. Economiser gas avoided = annual boiler gas use × economiser saving fraction.</p><p>Annual net savings = total avoided gas × 1,000 × gas tariff − useful delivered heat × 1,000 × 2% × €0.18/kWh − 2% of installed selling price. Emissions use 0.202 tCO₂/MWh of gas avoided. Prices include a 40% markup. The workbook's 15-year horizon and 8% discount rate are used for discounted net value.</p><p>These are scenario estimates, not engineering guarantees. Confirm compressor duty, recoverable temperatures, simultaneous hot-water demand, economiser feasibility, project pricing, grant eligibility, VAT and financing with a site survey. Grants shown are illustrative German assumptions, not Irish grant entitlements. Financing is a separate amortising-loan illustration and assumes no deposit, fees, tax effects or residual value.</p></div>
    </div></div>
  </section>;
}
