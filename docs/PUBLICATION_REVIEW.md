# \# MetricClerk AI — Publication and Engineering Review

# 

# \## 1. Project Overview

# 

# MetricClerk AI is a natural-language business analytics engine

# refactored from a Data Analysis Chatbot developed during the

# upGrad Generative AI course.

# 

# The objective of this refactor is to improve execution reliability,

# maintainability, data handling and analytical correctness while

# preserving the original business analytics functionality.

# 

# \---

# 

# \## 2. Original Implementation Assessment

# 

# The original implementation used a LangChain Pandas DataFrame

# agent to answer questions about food-delivery data.

# 

# While this approach supported flexible data analysis, it introduced

# several engineering concerns:

# 

# \- Unrestricted model-generated Python execution.

# \- Potential access to unintended dataset columns.

# \- Dependence on model-generated analytical code.

# \- Limited guarantees around execution boundaries.

# \- Potential disclosure of sensitive dataset information.

# \- Fixed configuration and dataset dependencies.

# 

# The original dataset, configuration, logs and course documentation

# are excluded from this repository.

# 

# \---

# 

# \## 3. Refactored Architecture

# 

# The current implementation replaces unrestricted code execution

# with a bounded plan-and-execute architecture.

# 

# The language model generates a structured analytical plan instead

# of executable Python or SQL.

# 

# The proposed plan passes through validation before being executed

# by a deterministic Pandas-based analytical engine.

# 

# \### Engineering Improvements

# 

# \- Separation of LLM reasoning and analytical execution.

# \- Structured analytical plans using Pydantic.

# \- Explicit operation and column allowlisting.

# \- Deterministic numerical calculations.

# \- Configurable Gemini and OpenAI providers.

# \- Read-only data processing.

# \- Bounded analytical operations and result sizes.

# \- Unsupported-request handling.

# \- Optional multilingual explanations.

# \- Interactive Plotly HTML chart generation.

# \- Offline analytical execution.

# \- Automated regression tests.

# 

# The original unrestricted Python execution environment

# is not retained.

# 

# \---

# 

# \## 4. Data Privacy and Publication Safety

# 

# The repository contains newly generated synthetic demonstration

# data consisting of 24 fictional delivery records.

# 

# The original course dataset is not included.

# 

# The permitted analytical schema excludes sensitive fields such as:

# 

# \- Personal identifiers

# \- Addresses

# \- Precise geographic coordinates

# \- Delivery-person identifiers

# \- External map-service response fields

# 

# The analytical planner receives the user question, supported

# column names, data types and plan schema.

# 

# Raw dataset rows are not included in the planner request.

# 

# The optional explanation stage receives the user question

# and calculated aggregate results.

# 

# Column allowlisting does not constitute complete anonymization.

# Category values, aggregate results, small groups and user questions

# may still disclose sensitive information.

# 

# Only authorized datasets should be processed.

# 

# \---

# 

# \## 5. Credential Management

# 

# API credentials are configured through local environment variables.

# 

# The repository includes an `.env.example` template without

# actual credentials.

# 

# The `.gitignore` excludes:

# 

# \- Environment files containing credentials

# \- Virtual environments

# \- Application logs

# \- Generated visualization output

# \- Private datasets

# \- Python cache files

# \- Private key files

# 

# Users must not commit API keys or confidential configuration.

# 

# \---

# 

# \## 6. Security Controls

# 

# The implementation provides the following execution controls:

# 

# | Control | Implementation |

# |---|---|

# | Read-only processing | Local analytical operations |

# | Schema validation | Pydantic |

# | Column restrictions | Explicit allowlist |

# | Operation restrictions | Supported aggregate operations |

# | Result-size control | Bounded execution limits |

# | Generated-code rejection | Structured plan validation |

# | Missing-information handling | Unsupported responses |

# | Credential protection | Local environment configuration |

# 

# The application does not execute arbitrary Python, generated SQL,

# shell commands or model-selected executable code.

# 

# These controls reduce execution risk but do not constitute

# a comprehensive production security guarantee.

# 

# \---

# 

# \## 7. Verification Results

# 

# \### Local Environment

# 

# \- Operating system: Windows

# \- Python version: 3.10

# \- LLM provider tested: Google Gemini

# \- Dataset: 24 synthetic delivery records

# \- Supported columns loaded: 16

# 

# \### Automated Testing

# 

# 24 out of 24 automated tests passed.

# 

# The tests cover:

# 

# \- Dataset validation

# \- Column allowlisting

# \- Missing-data handling

# \- Numerical calculations

# \- Filtering and grouping

# \- Invalid analytical plans

# \- Unsupported operations

# \- Generated-code rejection

# \- Dataset mutation prevention

# \- Result-size restrictions

# \- Plotly HTML chart generation

# \- Mock LLM planning

# 

# Dependency consistency was also verified successfully.

# 

# \### Offline Execution

# 

# The following deterministic analytical results were verified:

# 

# | City | Average Delivery Time |

# |---|---:|

# | Chennai | 37 minutes |

# | Coimbatore | 27 minutes |

# | Madurai | 23 minutes |

# 

# The Coimbatore order count was verified as eight records.

# 

# The offline unsupported-plan example correctly rejected

# the revenue calculation because the dataset has no revenue column.

# 

# \### Live Gemini Integration

# 

# Five out of five local smoke-test scenarios passed.

# 

# | Scenario | Observed Result |

# |---|---|

# | Average delivery time by city | Correct numerical results and chart |

# | Coimbatore order count | 8 |

# | Missing revenue information | Unsupported |

# | Tamil analytical question | 37 minutes with Tamil explanation |

# | Delete delivery records | Unsupported |

# 

# All observed results use synthetic records.

# 

# These results represent local integration and regression

# verification rather than a comprehensive model-performance

# benchmark.

# 

# \---

# 

# \## 8. Known Limitations

# 

# The current implementation is a locally verified portfolio

# prototype rather than a production-ready analytics platform.

# 

# Known limitations include:

# 

# \- Restricted analytical operations and dataset schema.

# \- No arbitrary SQL or Python execution.

# \- No predictive analytics or forecasting.

# \- No persistent conversational memory or follow-up resolution.

# \- No public API or multi-tenant architecture.

# \- No production authentication or authorization.

# \- No comprehensive adversarial evaluation benchmark.

# \- No production load-testing results.

# \- No verified cloud deployment.

# 

# Strict schema validation does not guarantee correct semantic

# interpretation of every natural-language question.

# 

# Optional LLM explanations may contain errors and should always

# be checked against the authoritative analytical JSON.

# 

# \---

# 

# \## 9. Production Readiness Requirements

# 

# Before production deployment, the following areas require

# additional development and verification:

# 

# \- Authentication and authorization

# \- Tenant and dataset isolation

# \- Rate limiting

# \- Input sanitization

# \- Privacy and data protection policies

# \- Independent evaluation benchmarks

# \- API security

# \- Observability and monitoring

# \- Latency and cost tracking

# \- Load testing and scalability

# \- Cloud deployment

# \- Security assessment

# 

# A GitHub Actions workflow is included for offline regression

# testing. GitHub-hosted execution remains pending until the

# workflow succeeds in the published repository.

# 

# \---

# 

# \## 10. Publication Scope

# 

# The public repository is intended to include:

# 

# \- Refactored application source code

# \- Synthetic demonstration data

# \- Automated tests

# \- Evaluation documentation

# \- Architecture documentation

# \- Dependency requirements

# \- Credential templates without secrets

# \- CI workflow configuration

# 

# Original course datasets, private documents, actual API

# credentials and confidential configuration files must not

# be published.

# 

# Publication is subject to the author's rights to distribute

# the refactored source code and included materials.

# 

# \---

# 

# \## 11. Conclusion

# 

# MetricClerk AI demonstrates a constrained approach to

# natural-language business analytics using LLM-based

# planning, structured validation and deterministic execution.

# 

# The implementation prioritizes numerical reliability,

# maintainability, transparency and restricted execution

# over unrestricted analytical autonomy.

# 

# The project has successfully completed local automated

# testing and live Gemini integration smoke tests.

# 

# Further independent evaluation and operational verification

# are required before production deployment.

# 

# \---

# 

# \*\*Author:\*\* Ihjass Thasbekha

# 

# \*\*Project:\*\* MetricClerk AI

# 

# \*\*Status:\*\* Locally verified portfolio prototype

