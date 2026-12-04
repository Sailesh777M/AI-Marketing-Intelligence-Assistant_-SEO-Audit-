import { useState } from 'react';
import { Activity, ArrowUpRight, CheckCircle2, CircleAlert, Clock3, ExternalLink, Gauge, Globe2, Image as ImageIcon, Link2, LoaderCircle, RotateCcw, Search, ShieldCheck, Sparkles, Tags, Type } from 'lucide-react';

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';
const cards = [
  { key: 'title_meta', label: 'Titles & descriptions', icon: Tags, weight: '25%' },
  { key: 'broken_links', label: 'Internal links', icon: Link2, weight: '20%' },
  { key: 'h1', label: 'H1 structure', icon: Type, weight: '20%' },
  { key: 'image_alt', label: 'Image alt text', icon: ImageIcon, weight: '15%' },
  { key: 'structured_data', label: 'Structured data', icon: Activity, weight: '20%' },
];
const scoreTone = n => n >= 85 ? 'good' : n >= 60 ? 'warn' : 'bad';
function metricSummary(key, m) {
  if (key === 'title_meta') return `${m.pages_analyzed - m.missing_titles.length - m.out_of_range_titles.length} of ${m.pages_analyzed} titles in range`;
  if (key === 'broken_links') return m.count ? `${m.count} broken destinations` : 'No broken destinations';
  if (key === 'h1') return `${m.pages_analyzed - m.no_h1.length - m.multiple_h1.length} of ${m.pages_analyzed} pages have one H1`;
  if (key === 'image_alt') return `${m.alt_percentage}% of images have non-empty alt`;
  return `${m.pages_with_data.length} of ${m.pages_with_data.length + m.pages_without_data.length} pages detected`;
}
function App() {
  const [url, setUrl] = useState(''); const [report, setReport] = useState(null); const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  async function runAudit(event) {
    event.preventDefault(); setError(''); setReport(null);
    if (!url.trim()) { setError('Enter a website URL to start the audit.'); return; }
    setBusy(true);
    try {
      const response = await fetch(`${API}/api/audit`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url: url.trim() }) });
      const body = await response.json();
      if (!response.ok) throw new Error(body.detail || 'The audit could not be completed.');
      setReport(body);
    } catch (err) { setError(err.message || 'Could not reach the audit API. Confirm the backend is running.'); }
    finally { setBusy(false); }
  }
  function reset() { setReport(null); setError(''); setUrl(''); window.scrollTo({ top: 0, behavior: 'smooth' }); }
  return <div className="app-shell">
    <header className="topbar"><a className="brand" href="#top"><span className="brand-mark"><Search size={18}/></span><span>seo<span className="brand-accent">scope</span></span></a><div className="top-meta"><span className="live-dot"/> Technical SEO audit <span className="top-divider"/> <span className="beta">WORKSPACE</span></div></header>
    <main id="top" className="main-wrap">
      <section className="hero"><div className="eyebrow"><ShieldCheck size={15}/> TECHNICAL SEO HEALTH CHECK</div><h1>See what’s holding<br className="desktop-break"/> your site back.</h1><p className="hero-copy">A focused audit of the technical signals that shape a stronger search experience.</p>
        <form className="audit-form" onSubmit={runAudit}><div className="input-wrap"><Globe2 size={19}/><input value={url} onChange={e => setUrl(e.target.value)} placeholder="Enter a website URL (e.g. example.com)" aria-label="Website URL" disabled={busy}/></div><button type="submit" disabled={busy}>{busy ? <><LoaderCircle className="spin" size={17}/> Auditing…</> : <>Audit website <ArrowUpRight size={17}/></>}</button></form>
        {error && <div className="error-box"><CircleAlert size={17}/><span>{error}</span></div>}
        {busy && <div className="progress-note"><span className="pulse"/> Crawling pages and checking on-page signals. This can take a minute for larger sites.</div>}
        <div className="trust-row"><span><CheckCircle2 size={14}/> Up to 25 pages</span><span><CheckCircle2 size={14}/> No account required</span><span><CheckCircle2 size={14}/> Findings, not guesses</span></div>
      </section>
      {!report && !busy && <section className="preview-grid"><div className="preview-intro"><span className="section-kicker">THE AUDIT</span><h2>Clarity across the<br/>technical essentials.</h2><p>Five measurable checks, one clear picture of where to focus next.</p></div><div className="preview-list">{cards.map(({key,label,icon:Icon,weight})=><div className="preview-item" key={key}><span className="metric-icon"><Icon size={18}/></span><span>{label}</span><span className="weight">{weight} weight</span></div>)}</div></section>}
      {report && <Report report={report} onReset={reset}/>}
      <footer><span>SEO SCOPE <span className="footer-dot">·</span> TECHNICAL AUDIT</span><span>Scores reflect only pages the crawler could analyze.</span></footer>
    </main>
  </div>;
}

function Report({report, onReset}) {
  const {metrics, score, recommendations, crawl_summary: summary, pages, crawl_errors: errors} = report;
  const details = {
    title_meta: <div className="detail-lines"><p><b>Missing titles</b> <span>{metrics.title_meta.missing_titles.length}</span></p><p><b>Titles outside 30–60 chars</b> <span>{metrics.title_meta.out_of_range_titles.length}</span></p><p><b>Missing descriptions</b> <span>{metrics.title_meta.missing_descriptions.length}</span></p><p><b>Descriptions outside 70–160 chars</b> <span>{metrics.title_meta.out_of_range_descriptions.length}</span></p></div>,
    broken_links: metrics.broken_links.items.length ? <div className="broken-list">{metrics.broken_links.items.map((item,i)=><div key={i}><span className="status-code">{item.status_code}</span><div><a href={item.destination_url} target="_blank" rel="noreferrer">{item.destination_url}<ExternalLink size={12}/></a><small>Linked from {item.source_url}</small></div></div>)}</div> : <div className="empty-success"><CheckCircle2 size={16}/> No broken internal links found.</div>,
    h1: <div className="detail-lines"><p><b>Pages with no H1</b><span>{metrics.h1.no_h1.length}</span></p><p><b>Pages with multiple H1s</b><span>{metrics.h1.multiple_h1.length}</span></p>{metrics.h1.no_h1.map(u=><UrlLine key={u} url={u}/>)}{metrics.h1.multiple_h1.map(x=><UrlLine key={x.url} url={`${x.url} (${x.count} H1s)`}/>)}</div>,
    image_alt: <><div className="alt-progress"><div className="alt-track"><span style={{width:`${metrics.image_alt.alt_percentage}%`}}/></div><b>{metrics.image_alt.alt_percentage}%</b></div><p className="micro-note">{metrics.image_alt.with_alt} of {metrics.image_alt.images} images have non-empty alt text. Presence does not measure meaning.</p><div className="url-list">{metrics.image_alt.pages.filter(p=>p.missing_alt).map(p=><UrlLine key={p.url} url={`${p.url} · ${p.missing_alt} missing`}/>)}</div></>,
    structured_data: <div className="detail-lines"><p><b>Pages with JSON-LD</b><span>{metrics.structured_data.pages_with_data.length}</span></p><p><b>Pages without detected data</b><span>{metrics.structured_data.pages_without_data.length}</span></p>{metrics.structured_data.pages_with_data.map(x=><UrlLine key={x.url} url={`${x.url} · ${x.types.join(', ')}`}/>)}</div>
  };
  return <section className="report">
    <div className="report-heading"><div><div className="section-kicker">AUDIT REPORT</div><h2>{report.submitted_url}</h2><p>Completed technical review <span className="footer-dot">·</span> {summary.pages_crawled} pages analyzed</p></div><button className="reset-button" onClick={onReset}><RotateCcw size={15}/> New audit</button></div>
    <div className="overview-grid"><div className="score-panel"><div className="score-top"><span>OVERALL SEO SCORE</span><Gauge size={18}/></div><div className={`score-value ${scoreTone(score.overall)}`}>{score.overall}<small>/100</small></div><div className="score-track"><span className={scoreTone(score.overall)} style={{width:`${score.overall}%`}}/></div><p>{score.overall >= 85 ? 'Strong technical foundations' : score.overall >= 60 ? 'Some opportunities to improve' : 'Several issues need attention'}</p></div><div className="crawl-panel"><div className="panel-title"><span className="metric-icon"><Globe2 size={17}/></span><div><b>Crawl summary</b><small>Audit coverage</small></div></div><div className="crawl-stats"><div><strong>{summary.pages_crawled}<small>/{summary.max_pages}</small></strong><span>pages crawled</span></div><div><strong>{summary.discovered_links_checked}</strong><span>links checked</span></div><div><strong className={summary.error_count?'text-warn':''}>{summary.error_count}</strong><span>crawl errors</span></div></div><div className="coverage-note">A crawl cap or inaccessible pages can leave part of a site unanalyzed.</div></div></div>
    <div className="section-heading"><div><span className="section-kicker">FIVE CORE SIGNALS</span><h3>Metric breakdown</h3></div><span className="weight-label">Weighted scoring</span></div>
    <div className="metric-grid">{cards.map(({key,label,icon:Icon,weight})=>{const value=score.metrics[key];return <article className="metric-card" key={key}><div className="metric-card-top"><span className="metric-icon"><Icon size={18}/></span><span className={`score-pill ${scoreTone(value)}`}>{Math.round(value)}<small>/100</small></span></div><h4>{label}</h4><p className="metric-summary">{metricSummary(key,metrics[key])}</p><div className="mini-track"><span className={scoreTone(value)} style={{width:`${value}%`}}/></div><div className="metric-detail">{details[key]}</div><div className="card-weight">WEIGHT <b>{weight}</b></div></article>})}</div>
    <div className="recommendation-panel"><div className="recommendation-title"><span className="ai-icon"><Sparkles size={18}/></span><div><span className="section-kicker">YOUR NEXT MOVES</span><h3>Action plan for this week</h3></div><span className={`source-badge ${recommendations.source}`}>{recommendations.source === 'gemini' ? 'GEMINI AI' : 'AUDIT-BASED'}</span></div><p className="assessment">{recommendations.assessment}</p>{recommendations.message && recommendations.source !== 'gemini' && <p className="fallback-note">{recommendations.message}</p>}<div className="actions-list">{recommendations.actions.map((action,i)=><div className="action-row" key={i}><span className={`priority ${action.priority.toLowerCase()}`}>{action.priority}</span><div><b>{action.action}</b><p>{action.why}</p>{action.affected_urls?.length>0 && <details><summary>View affected URLs ({action.affected_urls.length})</summary><div>{action.affected_urls.map(u=><UrlLine key={u} url={u}/>)}</div></details>}</div></div>)}</div></div>
    <div className="pages-panel"><div className="section-heading"><div><span className="section-kicker">PAGE BY PAGE</span><h3>Analyzed pages <small>({pages.length})</small></h3></div></div><div className="table-wrap"><table><thead><tr><th>Page</th><th>Title</th><th>Meta description</th><th>H1s</th><th>Images with alt</th><th>JSON-LD</th></tr></thead><tbody>{pages.map(page=><tr key={page.url}><td><a href={page.url} target="_blank" rel="noreferrer" className="page-link">{page.url}<ExternalLink size={12}/></a></td><td><Status ok={page.title.exists && page.title.in_range}/>{page.title.length} chars</td><td><Status ok={page.meta_description.exists && page.meta_description.in_range}/>{page.meta_description.length} chars</td><td><Status ok={page.h1.count===1}/>{page.h1.count}</td><td><Status ok={page.images.missing_alt===0}/>{page.images.with_alt}/{page.images.count}</td><td><Status ok={page.structured_data.detected}/>{page.structured_data.detected ? page.structured_data.types.join(', ') : 'None'}</td></tr>)}</tbody></table></div></div>
    {!!errors.length && <div className="errors-panel"><h3><CircleAlert size={17}/> Crawl errors ({errors.length})</h3>{errors.map((e,i)=><div key={i}><b>{e.url}</b><span>{e.status_code || 'Request failed'} · {e.message}</span></div>)}</div>}
    <p className="score-explainer"><Clock3 size={13}/> Overall score uses fixed weights: titles/meta 25%, broken links 20%, H1 20%, alt text 15%, structured data 20%. Crawl errors reduce coverage. JSON-LD presence does not guarantee rich results or better rankings.</p>
  </section>;
}
function UrlLine({url}) { return <div className="url-line">{url}</div>; }
function Status({ok}) { return <span className={`tiny-status ${ok?'ok':'issue'}`}>{ok?<CheckCircle2 size={12}/>:<CircleAlert size={12}/>}</span>; }

export default App;
