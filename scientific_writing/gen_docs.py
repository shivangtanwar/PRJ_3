#!/usr/bin/env python3
"""Generate Literature Review Table and Report — journal papers only."""

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH

# =============================================
# PART 1: Literature Review Table
# =============================================
doc = Document()

title = doc.add_heading('Literature Review Table', level=1)
subtitle = doc.add_paragraph()
subtitle.add_run('Topic: ').bold = True
subtitle.add_run('Cost-Recall Tradeoffs in Automated Smart Contract Security Analysis')
subtitle.add_run('\nCourse: ').bold = True
subtitle.add_run('Scientific Writing (SKL-4801)')
subtitle.add_run('\nGroup Members: ').bold = True
subtitle.add_run('Shivang & Vansh Jaitly')

doc.add_paragraph()

papers = [
    {
        "sno": "1",
        "author": "Z. Wei;\nChina",
        "ref": "[1]",
        "methodology": "Comprehensive survey covering smart contract quality assurance — from vulnerability taxonomy to detection and repair tools. Includes benchmark dataset of 10 common vulnerability types.",
        "highlights": "Published in ACM Computing Surveys (IF: 16.6). Covers full lifecycle from vulnerability understanding to tool evaluation. Provides unified quality assurance framework.",
        "weakness": "Survey-based — no new empirical evaluation. Does not measure operational failure rates of tools.",
        "remarks": "Authoritative survey providing context for GuardChain. Confirms that operational cost-recall analysis is a gap in the literature."
    },
    {
        "sno": "2",
        "author": "H. Chu;\nChina",
        "ref": "[2]",
        "methodology": "Systematic survey analysing vulnerability data sources, detection methods (including ML-based), and repair strategies for smart contracts.",
        "highlights": "Published in Information and Software Technology (IF: 3.9). Classifies detection approaches into static, dynamic, formal, and ML categories. Reviews vulnerability injection methods.",
        "weakness": "Survey paper — no empirical comparison of tools under CI/CD constraints. Does not address cost-effectiveness.",
        "remarks": "Validates that ML-based and hybrid detection approaches are emerging trends. GuardChain bridges the gap between these methods and practical CI deployment."
    },
    {
        "sno": "3",
        "author": "Z. A. Khan;\nUSA",
        "ref": "[3]",
        "methodology": "Reviews 41 smart contract analysis tools, categorising their vulnerability detection techniques (VDTs). Covers both Solidity source and EVM bytecode analysis.",
        "highlights": "Published in IEEE Access (IF: 3.9). Most comprehensive tool-by-tool feature comparison. Maps tool capabilities against SWC vulnerability taxonomy.",
        "weakness": "Catalogues tool features but does not empirically evaluate them. No cost, failure rate, or recall analysis.",
        "remarks": "Provides taxonomic basis for GuardChain's tool selection. Confirms no prior work systematically evaluates operational tradeoffs."
    },
    {
        "sno": "4",
        "author": "B. Li;\nChina",
        "ref": "[4]",
        "methodology": "ReDefender — automated reentrancy vulnerability detection using code property graphs and inter-contract analysis. Evaluated on 5,193 real-world contracts.",
        "highlights": "Published in IEEE Transactions on Reliability (IF: 5.0). Detects both same-function and cross-function reentrancy. 97.2% precision, 94.4% recall on benchmark.",
        "weakness": "Targets only reentrancy (SWC-107). Single vulnerability class — not a comparative multi-tool study.",
        "remarks": "Shows high recall is achievable for specific vulnerability types. GuardChain evaluates multi-class detection across entire SWC taxonomy."
    },
    {
        "sno": "5",
        "author": "Z. Li;\nChina",
        "ref": "[5]",
        "methodology": "VulHunter — bytecode-level vulnerability detection using Multiple Instance Learning. Tested on large-scale dataset of compiled smart contracts.",
        "highlights": "Published in IEEE Transactions on Software Engineering (IF: 7.4). Bytecode-level analysis enables detection without source code. Scales to deployed contracts.",
        "weakness": "ML-based approach — effectiveness depends on training data quality. Does not evaluate operational reliability (timeouts, crashes).",
        "remarks": "Represents state-of-art in ML-based detection published in top SE journal. GuardChain differs by evaluating traditional tools under operational constraints."
    },
    {
        "sno": "6",
        "author": "S.-J. Hwang;\nSouth Korea",
        "ref": "[6]",
        "methodology": "CodeNet — convolutional neural network architecture targeting smart contract vulnerability detection from source code. Trains on known vulnerable/safe contracts.",
        "highlights": "Published in IEEE Access (IF: 3.9). Uses code-targeted CNN for pattern learning. Achieves competitive accuracy on standard benchmarks.",
        "weakness": "Deep learning black-box — lacks interpretability. Evaluated on clean benchmarks, not under CI/CD operational conditions.",
        "remarks": "Demonstrates DL-based approaches as alternative to traditional analysis. GuardChain focuses on established tools (Slither, Mythril, Echidna) used in practice."
    },
    {
        "sno": "7",
        "author": "L. Casoni;\nItaly",
        "ref": "[7]",
        "methodology": "Regression testing and mutation testing strategy for Solidity smart contracts. Designed to reduce redundant testing effort in CI/CD pipelines.",
        "highlights": "Published in Software Quality Journal (IF: 2.0). Directly addresses CI/CD integration efficiency. Proposes cost-effective regression approach.",
        "weakness": "Focuses on mutation testing, not vulnerability detection. Does not compare analysis tools or measure recall.",
        "remarks": "Most closely related to GuardChain's CI/CD cost-effectiveness concern. Validates that testing cost in smart contracts is an active research area."
    },
    {
        "sno": "8",
        "author": "Z. Wei;\nChina",
        "ref": "[8]",
        "methodology": "Multi-Relational Nested Graph Convolutional Network for locating vulnerable functions in smart contracts. Tested on real-world datasets.",
        "highlights": "Published in Journal of Systems and Software (IF: 3.5). Function-level granularity — useful as CI/CD pre-deployment check. Graph-based approach captures code relationships.",
        "weakness": "ML-based — requires training data. Does not evaluate against traditional static/symbolic tools.",
        "remarks": "Demonstrates function-level vulnerability localisation for CI pipelines. GuardChain evaluates traditional tool pipelines which this could complement."
    },
    {
        "sno": "9",
        "author": "E. Iuliano;\nItaly",
        "ref": "[9]",
        "methodology": "Updated systematic literature review cataloguing 192 vulnerability types across 13 categories, 219 detection tools, and 133 benchmarks in smart contract security.",
        "highlights": "Published in Journal of Systems and Software (IF: 3.5). Most comprehensive taxonomy to date. Systematically identifies evaluation methodology gaps.",
        "weakness": "Literature review — no empirical evaluation. Does not address operational reliability or cost-recall tradeoffs.",
        "remarks": "Confirms the operational evaluation gap GuardChain addresses. Provides the vulnerability taxonomy context for GuardChain's SWC selection."
    },
    {
        "sno": "10",
        "author": "T. Chen;\nChina",
        "ref": "[10]",
        "methodology": "GasChecker — scalable analysis for discovering gas-inefficient patterns and DoS vulnerabilities (SWC-126, SWC-128) in Ethereum smart contracts.",
        "highlights": "Published in Empirical Software Engineering (IF: 4.1). Addresses under-studied vulnerability classes (gas optimisation, DoS). Empirical analysis on real contracts.",
        "weakness": "Focuses on gas-related issues specifically. Does not compare multiple general-purpose analysis tools.",
        "remarks": "Relevant because SWC-128 (DoS with Gas Limit) is a blind spot for both Slither and Mythril in the GuardChain benchmark."
    },
]

table = doc.add_table(rows=1, cols=7)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.style = 'Table Grid'

headers = ['S.No.', 'First Author;\nCountry', 'Reference', 'Methodology', 'Highlights', 'Weakness\n(If any)', 'Remarks']
for i, header in enumerate(headers):
    cell = table.rows[0].cells[i]
    para = cell.paragraphs[0]
    run = para.add_run(header)
    run.bold = True
    run.font.size = Pt(9)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER

for paper in papers:
    row = table.add_row()
    values = [paper["sno"], paper["author"], paper["ref"],
              paper["methodology"], paper["highlights"], paper["weakness"], paper["remarks"]]
    for i, val in enumerate(values):
        cell = row.cells[i]
        para = cell.paragraphs[0]
        run = para.add_run(val)
        run.font.size = Pt(8)

widths = [Cm(1), Cm(2.5), Cm(1.2), Cm(5), Cm(4.5), Cm(4.5), Cm(4)]
for row in table.rows:
    for i, width in enumerate(widths):
        row.cells[i].width = width

doc.add_paragraph()
note = doc.add_paragraph()
note.add_run('Paper Assignment:').bold = True
note.add_run('\n  Shivang: Papers [1]–[5]')
note.add_run('\n  Vansh Jaitly: Papers [6]–[10]')

doc.add_paragraph()
doc.add_heading('Full References (IEEE Format)', level=2)
refs = [
    '[1] Z. Wei, J. Sun, Z. Zhang, X. Zhang, X. Yang, and L. Zhu, "Survey on Quality Assurance of Smart Contracts," ACM Computing Surveys, vol. 57, no. 2, art. 32, pp. 1–36, Sep. 2024. doi: 10.1145/3695864',
    '[2] H. Chu, P. Zhang, H. Dong, Y. Xiao, S. Ji, and W. Li, "A Survey on Smart Contract Vulnerabilities: Data Sources, Detection and Repair," Information and Software Technology, vol. 159, art. 107221, Apr. 2023. doi: 10.1016/j.infsof.2023.107221',
    '[3] Z. A. Khan and A. S. Namin, "A Survey of Vulnerability Detection Techniques by Smart Contract Tools," IEEE Access, vol. 12, pp. 70870–70910, May 2024. doi: 10.1109/ACCESS.2024.3401623',
    '[4] B. Li, Z. Pan, and T. Hu, "ReDefender: Detecting Reentrancy Vulnerabilities in Smart Contracts Automatically," IEEE Transactions on Reliability, vol. 71, no. 2, pp. 984–999, Jun. 2022. doi: 10.1109/TR.2022.3161634',
    '[5] Z. Li et al., "VulHunter: Hunting Vulnerable Smart Contracts at EVM Bytecode-Level via Multiple Instance Learning," IEEE Transactions on Software Engineering, vol. 49, no. 11, pp. 4886–4916, Nov. 2023. doi: 10.1109/TSE.2023.3317209',
    '[6] S.-J. Hwang, S.-H. Choi, J. Shin, and Y.-H. Choi, "CodeNet: Code-Targeted Convolutional Neural Network Architecture for Smart Contract Vulnerability Detection," IEEE Access, vol. 10, pp. 32595–32607, 2022. doi: 10.1109/ACCESS.2022.3161304',
    '[7] L. Casoni and A. Polini, "A Regression Strategy and Tool for Mutation Testing of Solidity Smart Contracts," Software Quality Journal, vol. 32, no. 1, pp. 225–253, 2023. doi: 10.1007/s11219-023-09637-1',
    '[8] Z. Wei et al., "Vulnerable Smart Contract Function Locating Based on Multi-Relational Nested Graph Convolutional Network," Journal of Systems and Software, vol. 204, art. 111775, Oct. 2023. doi: 10.1016/j.jss.2023.111775',
    '[9] E. Iuliano and D. Di Nucci, "Smart Contract Vulnerabilities, Tools, and Benchmarks: An Updated Systematic Literature Review," Journal of Systems and Software, vol. 214, art. 112070, Aug. 2024. doi: 10.1016/j.jss.2024.112070',
    '[10] T. Chen et al., "GasChecker: Scalable Analysis for Discovering Gas-Inefficient Smart Contracts," Empirical Software Engineering, vol. 28, no. 3, art. 70, 2023. doi: 10.1007/s10664-023-10298-8',
]
for ref in refs:
    p = doc.add_paragraph(ref, style='List Number')
    p.runs[0].font.size = Pt(9)

doc.save('/home/shebang/PRJ_3/scientific_writing/Literature_Review_Table.docx')
print("✓ Saved Literature_Review_Table.docx — ALL 10 papers from reputed journals")


# =============================================
# PART 2: Literature Review Report
# =============================================
doc2 = Document()
doc2.add_heading('Literature Review: Cost-Recall Tradeoffs in Automated Smart Contract Security Analysis', level=1)

meta = doc2.add_paragraph()
meta.add_run('Course: ').bold = True
meta.add_run('Scientific Writing (SKL-4801)')
meta.add_run('\nGroup Members: ').bold = True
meta.add_run('Shivang & Vansh Jaitly')
meta.add_run('\nDate: ').bold = True
meta.add_run('April 2026')
doc2.add_paragraph()

sections = [
    ("1. Introduction", None),
    (None, (
        "Smart contracts are self-executing programs deployed on blockchain platforms such as Ethereum, "
        "collectively managing over $100 billion in digital assets. Their immutability post-deployment means "
        "that security vulnerabilities can lead to irreversible financial losses, as evidenced by incidents "
        "such as the DAO hack ($60M, 2016), the Parity wallet freeze ($280M, 2017), and the Ronin bridge "
        "exploit ($625M, 2022). In response, developers increasingly embed automated security analysis tools "
        "into continuous integration and continuous deployment (CI/CD) pipelines to catch vulnerabilities before "
        "deployment. Three dominant analysis paradigms have emerged: static analysis, which pattern-matches "
        "known vulnerability signatures in source code with sub-second execution times; symbolic execution, "
        "which systematically explores program execution paths using constraint solving but requires "
        "significantly higher computational resources; and property-based fuzzing, which tests user-defined "
        "invariants through randomised transaction sequences. A fundamental assumption in the field is that "
        "combining these heterogeneous tools yields better vulnerability coverage than any single tool. "
        "This review examines published journal literature to determine whether this assumption has been "
        "rigorously validated under real-world operational constraints."
    )),
    ("2. Overview of Key Studies", None),
    (None, (
        "Recent journal publications provide comprehensive taxonomies of smart contract security. Wei et al. "
        "[1], published in ACM Computing Surveys, offer a quality assurance framework spanning vulnerability "
        "taxonomy, detection tools, and repair strategies. Their work identifies significant gaps in how tools "
        "are evaluated in practice, noting that most evaluations focus on detection accuracy without considering "
        "deployment context. Chu et al. [2], in Information and Software Technology, systematically classify "
        "detection approaches into four categories — static, dynamic, formal verification, and machine learning "
        "— observing the emergence of hybrid methods that combine multiple paradigms. Khan and Namin [3], in "
        "IEEE Access, survey 41 tools and map their detection capabilities against the Smart Contract Weakness "
        "(SWC) vulnerability taxonomy, providing the most extensive tool-by-tool feature comparison available "
        "in the literature. Iuliano and Di Nucci [9] extend this mapping further in the Journal of Systems and "
        "Software, cataloguing 192 vulnerability types across 13 categories, 219 detection tools, and 133 "
        "evaluation benchmarks, making it the most comprehensive taxonomy to date."
    )),
    (None, (
        "Beyond survey and taxonomy work, several journal articles investigate specific detection techniques "
        "in depth. Li et al. [4] present ReDefender in IEEE Transactions on Reliability, targeting reentrancy "
        "vulnerabilities — one of the most exploited smart contract flaws — achieving 97.2% precision and "
        "94.4% recall using code property graphs and inter-contract analysis on 5,193 real-world contracts. "
        "Li et al. [5] publish VulHunter in IEEE Transactions on Software Engineering, demonstrating "
        "bytecode-level vulnerability detection via Multiple Instance Learning that scales to deployed contracts "
        "without requiring source code access. Hwang et al. [6] propose CodeNet in IEEE Access, applying "
        "convolutional neural networks for vulnerability pattern recognition from source code, while Wei et al. "
        "[8], in the Journal of Systems and Software, introduce multi-relational graph convolutional networks "
        "for function-level vulnerability localisation suitable as a CI/CD pre-deployment check."
    )),
    (None, (
        "Two papers address practical deployment concerns most directly. Casoni and Polini [7] publish in the "
        "Software Quality Journal a mutation testing strategy specifically designed to reduce redundant testing "
        "effort in Solidity CI/CD pipelines. This is the only journal publication identified that directly "
        "addresses testing cost-effectiveness for smart contracts, though it focuses on mutation testing rather "
        "than vulnerability detection recall. Chen et al. [10], in Empirical Software Engineering, analyse "
        "gas-related vulnerabilities and Denial-of-Service patterns (SWC-126, SWC-128) that represent persistent "
        "blind spots for mainstream analysis tools, demonstrating that certain vulnerability classes remain "
        "critically under-studied despite their significant practical impact on deployed contracts."
    )),
    ("3. Identified Research Gap", None),
    (None, (
        "The reviewed literature reveals a systematic gap. Survey papers [1][2][3][9] comprehensively catalogue "
        "tools and vulnerabilities but do not empirically evaluate their operational performance under deployment "
        "constraints. Tool papers [4][5][6][8] report detection accuracy — precision, recall, and F1 scores — "
        "on curated benchmarks under ideal laboratory conditions where every analysis runs to completion "
        "successfully. Critically, none of these studies distinguish between conditional recall (the fraction "
        "of vulnerabilities detected among contracts where analysis completed successfully) and operational "
        "recall (the fraction detected across all contracts including those where the tool timed out or crashed). "
        "This distinction is analogous to the per-protocol versus intention-to-treat separation established in "
        "clinical trial methodology. Tool failure rates — timeouts, crashes, and resource exhaustion — are not "
        "reported as first-class evaluation metrics in any reviewed publication. Cost-recall tradeoffs across "
        "multiple execution policies remain unquantified. The cost-effectiveness work [7] addresses testing "
        "effort but not vulnerability detection. No publication evaluates severity-based gating strategies for "
        "intelligently routing contracts to appropriate analysis tools based on initial findings."
    )),
    ("4. Implications for Proposed Research", None),
    (None, (
        "This gap directly motivates the GuardChain study, which constructs a unified analysis pipeline "
        "integrating three complementary tools — Slither (static analysis), Mythril (symbolic execution), and "
        "Echidna (property-based fuzzing) — and evaluates it on a stratified 38-contract benchmark containing "
        "36 ground-truth vulnerability instances across 13 SWC classes. The study introduces dual recall "
        "metrics (conditional and operational), evaluates three execution policies (single-tool baseline, full "
        "combined, and severity-gated), and pre-registers three hypotheses with frozen acceptance thresholds. "
        "By formalising the conditional-versus-operational recall distinction, quantifying the cost-recall Pareto "
        "frontier, and decomposing tool complementarity into structural potential and reliability tax, this "
        "research addresses a systematic evaluation gap that is consistently present across all ten reviewed "
        "journal articles. The findings have implications beyond smart contract security for any domain where "
        "computationally expensive analysis tools fail on a non-trivial fraction of inputs."
    )),
]

for heading, body in sections:
    if heading:
        doc2.add_heading(heading, level=2)
    if body:
        p = doc2.add_paragraph(body)
        for run in p.runs:
            run.font.size = Pt(11)

# Count words
word_count = sum(len(b.split()) for _, b in sections if b)
print(f"Report word count (body): {word_count}")

doc2.add_heading('References', level=2)
for ref in refs:
    p = doc2.add_paragraph(ref)
    for run in p.runs:
        run.font.size = Pt(9)

doc2.save('/home/shebang/PRJ_3/scientific_writing/Literature_Review_Report.docx')
print("✓ Saved Literature_Review_Report.docx — journal references only")
