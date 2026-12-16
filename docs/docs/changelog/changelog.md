# Changelog

## [15.15.0](https://github.com/equinor/ecalc/compare/v15.14.0...v15.15.0) (2026-12-16)


### ⚠ BREAKING CHANGES

* Unit.POLYTROPIC_HEAD_KILO_JOULE_PER_KG, POLYTROPIC_HEAD_JOULE_PER_KG and POLYTROPIC_HEAD_METER_LIQUID_COLUMN are removed. Use the HEAD_* names instead.

### Features

* rename head units to HEAD_* and add m3/d liquid rate unit ([#2025](https://github.com/equinor/ecalc/issues/2025)) ([eed75a5](https://github.com/equinor/ecalc/commit/eed75a5154d69be138d3d77bbd925f982e36a2c4))


### Bug Fixes

* wrap flash errors in process unit ([0fe46db](https://github.com/equinor/ecalc/commit/0fe46db5d2b1e69469b3889cc4bf33b0f8eae5e3))


### Documentation

* **libecalc:** walkthrough proposal for the NextGen example model ([#2017](https://github.com/equinor/ecalc/issues/2017)) ([d07e2a7](https://github.com/equinor/ecalc/commit/d07e2a790d4c95aa399acb9efb1e2057bbd57a8d))


### Miscellaneous Chores

* **deps:** bump googleapis/release-please-action from 5.0.0 to 5.0.1 ([ae4c33a](https://github.com/equinor/ecalc/commit/ae4c33aa63888eef0335a2a52f4d5aa8ca4b8889))


### Continuous Integration

* make libecalc PyPI publish idempotent and pinned to release commit ([e38f3f2](https://github.com/equinor/ecalc/commit/e38f3f247f734ca05c57be9ebf016f8146c20053))

## [15.14.0](https://github.com/equinor/ecalc/compare/v15.13.0...v15.14.0) (2026-12-14)


### Features

* **libecalc:** add minimum load support to Converter ([#2008](https://github.com/equinor/ecalc/issues/2008)) ([3f548e4](https://github.com/equinor/ecalc/commit/3f548e49ed8ee70e7f0c9d8cec1402a4622eb05d))
* **libecalc:** add MINIMUM_LOAD dispatch limit to junction inputs ([#2010](https://github.com/equinor/ecalc/issues/2010)) ([e8bd6b9](https://github.com/equinor/ecalc/commit/e8bd6b99f603b9adc621b473470cdc2bd00e5bf6))
* **libecalc:** backoff/exclusion algorithm for minimum load in PriorityDispatch ([#2009](https://github.com/equinor/ecalc/issues/2009)) ([3492c2d](https://github.com/equinor/ecalc/commit/3492c2d60fe04484d3bc44d3cee753290e08cc11))


### Bug Fixes

* **libecalc:** report below-minimum-load from YAML energy units (equinor/ecalc-internal[#2557](https://github.com/equinor/ecalc/issues/2557)) ([#2018](https://github.com/equinor/ecalc/issues/2018)) ([b44eb48](https://github.com/equinor/ecalc/commit/b44eb48f2f2794428c51a12cb9235029801d49f0))

## [15.13.0](https://github.com/equinor/ecalc/compare/v15.12.0...v15.13.0) (2026-12-11)


### Features

* add INACTIVE to common stream settings ([#2015](https://github.com/equinor/ecalc/issues/2015)) ([06bdb73](https://github.com/equinor/ecalc/commit/06bdb730e7e86b4a03c4736de90fd11739a63642))
* add m3/h unit ([#2007](https://github.com/equinor/ecalc/issues/2007)) ([937eb8b](https://github.com/equinor/ecalc/commit/937eb8bdbd4357c44b8b94a3142f97fab97d8e08))
* key rate fractions and inlet streams by pipeline name ([#1995](https://github.com/equinor/ecalc/issues/1995)) ([15d2520](https://github.com/equinor/ecalc/commit/15d2520e31a38fd44dc4c9d94c5678bd69aa8eb5))


### Bug Fixes

* **libecalc.fixtures:** fix export train compressor flash failures ([#2001](https://github.com/equinor/ecalc/issues/2001)) ([69abf40](https://github.com/equinor/ecalc/commit/69abf400b8a61cbab30a08780fffc5284faaeaa3))
* replace orjson with pydantic_core in json output ([c1d9387](https://github.com/equinor/ecalc/commit/c1d9387959828dcec39413185ee3876f19f55410))
* validate electrical motor and cable efficiency range ([#2013](https://github.com/equinor/ecalc/issues/2013)) ([662b208](https://github.com/equinor/ecalc/commit/662b208b04175ffc9a1fdd2ad7ee50f234fc24fe))


### Miscellaneous Chores

* **deps:** bump actions/setup-node from 7.1.0 to 7.2.0 ([08587eb](https://github.com/equinor/ecalc/commit/08587eb52fca303e71cfe9245b79882138f9656f))
* **deps:** bump astral-sh/setup-uv from 10.4.0 to 10.4.1 ([510ebe5](https://github.com/equinor/ecalc/commit/510ebe5efb0e90aab0e92ddcd2265510e1631519))
* **deps:** bump astral-sh/setup-uv from 10.4.1 to 10.4.2 ([868b71d](https://github.com/equinor/ecalc/commit/868b71d44b90971fba63caedf4fc30fb32c4b588))


### Code Refactoring

* allow gas stream distribution settings to leave out items ([#2011](https://github.com/equinor/ecalc/issues/2011)) ([327d655](https://github.com/equinor/ecalc/commit/327d655cd13409d171d350be9a58fbbeacae5ffd))
* key stream distribution streams by item ([#2006](https://github.com/equinor/ecalc/issues/2006)) ([ac2f555](https://github.com/equinor/ecalc/commit/ac2f5555d523c2d0be2ab092a900b77fb03bce02))

## [15.12.0](https://github.com/equinor/ecalc/compare/v15.11.0...v15.12.0) (2026-12-07)


### ⚠ BREAKING CHANGES

* **ecalc-neqsim-wrapper:** Py4JConfig.download_jar has been removed and NeqSim.jar is no longer shipped with libecalc. The jar is downloaded to Py4JConfig.cache_dir (default ~/.cache/neqsim) on first use, so network access is required unless the cache is pre-seeded.

### Features

* **ecalc-neqsim-wrapper:** always download NeqSim jar, drop bundled jar ([4e31ad1](https://github.com/equinor/ecalc/commit/4e31ad1ef06b2a083f20eac2b16ada8b3a9287ed))


### Miscellaneous Chores

* update README with java version ([e27ed96](https://github.com/equinor/ecalc/commit/e27ed9692c2aaaa95b5cf88884fd9778183f7015))

## [15.11.0](https://github.com/equinor/ecalc/compare/v15.10.0...v15.11.0) (2026-12-07)


### Features

* add apply_configurations for process units ([#1987](https://github.com/equinor/ecalc/issues/1987)) ([4ebddd7](https://github.com/equinor/ecalc/commit/4ebddd70ea1240dea25eaf0c89652cf46a9a91bd))
* add REBUNDLE support to pump pipelines ([#1994](https://github.com/equinor/ecalc/issues/1994)) ([5c15fca](https://github.com/equinor/ecalc/commit/5c15fca67f9429f59fc19857265e1f5ecc53bcf2))
* drive a pump with a drive train ([#1989](https://github.com/equinor/ecalc/issues/1989)) ([9ef96c8](https://github.com/equinor/ecalc/commit/9ef96c89a04b5c4316ba14be89c43620a6d37279))


### Documentation

* create another minimal yaml example for reference (for pump and with 1 failing period) ([#1993](https://github.com/equinor/ecalc/issues/1993)) ([b918ae9](https://github.com/equinor/ecalc/commit/b918ae96dd1afc88aa4ad8714234ebd14586c665))


### Miscellaneous Chores

* add yaml example for splitter and mixer ([#1992](https://github.com/equinor/ecalc/issues/1992)) ([4d7b22b](https://github.com/equinor/ecalc/commit/4d7b22bf347303bb398cb3898a98ce089a393f0e))
* expose pumps shafts ([#1991](https://github.com/equinor/ecalc/issues/1991)) ([71224bc](https://github.com/equinor/ecalc/commit/71224bc1b652f8559d2ca5a68c20c842c56e3074))
* upgrade dependencies for week 50. Auto-generated by devCalc ([bafefe0](https://github.com/equinor/ecalc/commit/bafefe0ee63e88d09f862c7aab4d24ffcec053c1))

## [15.10.0](https://github.com/equinor/ecalc/compare/v15.9.0...v15.10.0) (2026-12-01)


### Features

* evaluate pump simulations ([#1977](https://github.com/equinor/ecalc/issues/1977)) ([10a8b05](https://github.com/equinor/ecalc/commit/10a8b058043409af5adc71834d55e93edd8cee59))


### Bug Fixes

* handle splitter offtake in feasibility rate search ([#1981](https://github.com/equinor/ecalc/issues/1981)) ([67b73b7](https://github.com/equinor/ecalc/commit/67b73b7a2f49319931a290a1f3b979b0acb532e4))
* **libecalc:** skip solving common-stream trains given no feed share ([#1986](https://github.com/equinor/ecalc/issues/1986)) ([cefa25c](https://github.com/equinor/ecalc/commit/cefa25ca4d3556ddee84f9f3f06ce7af6dcedabb))


### Miscellaneous Chores

* **deps:** bump actions/dependency-review-action from 5.0.0 to 5.0.1 ([#1974](https://github.com/equinor/ecalc/issues/1974)) ([ba39280](https://github.com/equinor/ecalc/commit/ba39280f9e395fb07b33a3014fe38ffcd61d66ed))
* **deps:** bump astral-sh/setup-uv from 10.3.3 to 10.4.0 ([#1978](https://github.com/equinor/ecalc/issues/1978)) ([485cd9d](https://github.com/equinor/ecalc/commit/485cd9d7b583d68174fda9883894243771d4cebf))
* **deps:** bump cross-spawn ([#1988](https://github.com/equinor/ecalc/issues/1988)) ([46ae6c2](https://github.com/equinor/ecalc/commit/46ae6c232bda3ed1eb61177ebac545af6ba9777f))
* **deps:** bump zizmorcore/zizmor-action from 0.8.1 to 0.9.2 ([#1984](https://github.com/equinor/ecalc/issues/1984)) ([94ceabd](https://github.com/equinor/ecalc/commit/94ceabdd3919fbda139b26197a1eb3eab3faeb8d))
* scope legacy code rule to NextGen packages ([3a58cc0](https://github.com/equinor/ecalc/commit/3a58cc04438aa885df6764ee4cc62fd4c3a3ee24))
* upgrade dependencies for week 49. Auto-generated by devCalc ([#1985](https://github.com/equinor/ecalc/issues/1985)) ([49d3d13](https://github.com/equinor/ecalc/commit/49d3d13c5a1a6ca685bc85faec9e569ef0596da2))

## [15.9.0](https://github.com/equinor/ecalc/compare/v15.8.0...v15.9.0) (2026-11-25)


### Features

* add TIMELINE.PHASES ([#1973](https://github.com/equinor/ecalc/issues/1973)) ([3592a5f](https://github.com/equinor/ecalc/commit/3592a5fab75635d9430bd80e79cb944937a50a3b))
* **libecalc.fixtures:** bridge nextgen example model gaps with electrical bus ([#1972](https://github.com/equinor/ecalc/issues/1972)) ([f67354a](https://github.com/equinor/ecalc/commit/f67354aef0922f3f28569662a7eb3af4790b8739))
* **libecalc:** compose GENERATOR_SET as curve-or-engine-driven MODEL ([#1967](https://github.com/equinor/ecalc/issues/1967)) ([2812782](https://github.com/equinor/ecalc/commit/2812782eda6d6224e4be1fc873839947b0097809))
* make process pipelines and inlet streams lists identified by name ([#1962](https://github.com/equinor/ecalc/issues/1962)) ([d4bbe9d](https://github.com/equinor/ecalc/commit/d4bbe9d73ee32d00645925621a9b8eec47b75925))
* remove yaml version ([afd3dd7](https://github.com/equinor/ecalc/commit/afd3dd7cd0da75238297324331e7d878f77bdf8b))
* schema generator ([81110e6](https://github.com/equinor/ecalc/commit/81110e6ac6fc49534cee9f8c23c7f8058595b55a))
* support multiple pressure targets in feasibility solver ([#1970](https://github.com/equinor/ecalc/issues/1970)) ([98a72c3](https://github.com/equinor/ecalc/commit/98a72c383ec2e85c0a1cfa5bbf6b677876c9e124))


### Bug Fixes

* **libecalc:** report each duplicate reference with its own location and message ([#1961](https://github.com/equinor/ecalc/issues/1961)) ([b016ca5](https://github.com/equinor/ecalc/commit/b016ca59cd57b75ec6edeccb9a7e10db5ef15172)), closes [#2471](https://github.com/equinor/ecalc/issues/2471)
* validate energy connections ([1f1ad7e](https://github.com/equinor/ecalc/commit/1f1ad7e7f4e77963576634852093cf7f0be16d0c))


### Documentation

* document pump changes ([5324e4e](https://github.com/equinor/ecalc/commit/5324e4e7778eb01d95e366bb37d4a107c8e57116))
* yaml version was removed ([d9e1826](https://github.com/equinor/ecalc/commit/d9e1826c917abe10cb66420a75002fbc26df65c3))


### Miscellaneous Chores

* upgrade dependencies for week 48. Auto-generated by devCalc ([#1971](https://github.com/equinor/ecalc/issues/1971)) ([f9530be](https://github.com/equinor/ecalc/commit/f9530be7e88ff090b83bb2ce6725ae574b8f5bb8))


### Code Refactoring

* time-aware pump objects, pump yaml and mapping ([1e70224](https://github.com/equinor/ecalc/commit/1e7022450f5930b470d0c3717b7d6516a472b112))


### Continuous Integration

* changelog freeze race condition ([f8aac0f](https://github.com/equinor/ecalc/commit/f8aac0fe5b2450b6b1598268d07d995580c1b39c))
* skip freeze for patch release ([1d6d57b](https://github.com/equinor/ecalc/commit/1d6d57bb93cfb3529e7016698085e488ffc69afc))

## [15.8.0](https://github.com/equinor/ecalc/compare/v15.7.0...v15.8.0) (2026-11-19)


### Features

* support gas turbine and diesel engine model change at events ([#1953](https://github.com/equinor/ecalc/issues/1953)) ([e0cdce1](https://github.com/equinor/ecalc/commit/e0cdce16b48558a07f12e33fa9826f94f99859b0))


### Bug Fixes

* add unused source validation ([3973085](https://github.com/equinor/ecalc/commit/3973085ac9e52f838db2ecdda7364e49e2fe3a8d))
* close file handle leak when unpacking zip uploads ([0a9bc08](https://github.com/equinor/ecalc/commit/0a9bc08fa3528ab7962515211f6700ede570d1d7))
* resolve user-chosen keys in get_file_context case-sensitively ([#2470](https://github.com/equinor/ecalc/issues/2470)) ([#1960](https://github.com/equinor/ecalc/issues/1960)) ([45c9d3f](https://github.com/equinor/ecalc/commit/45c9d3f8a8f048bcc2457bcd9aaaec8868bcbcff))


### Code Refactoring

* remove unused file_io module ([dac1651](https://github.com/equinor/ecalc/commit/dac1651a6387bda81d61c42d3e163ae489318944))
* rename EVENTS to CHANGES on units and pipelines ([#1959](https://github.com/equinor/ecalc/issues/1959)) ([a9fecc6](https://github.com/equinor/ecalc/commit/a9fecc6214312d86f97592997c778412e3751823))

## [15.7.0](https://github.com/equinor/ecalc/compare/v15.6.0...v15.7.0) (2026-11-17)


### Features

* add option to link to docs in exceptions ([bb8cb93](https://github.com/equinor/ecalc/commit/bb8cb93c6a4f61ab20062e716838bd2defd67459))
* **libecalc.core:** add DIESEL_ENGINE reusing performance-curve definitions ([#1940](https://github.com/equinor/ecalc/issues/1940)) ([9422bbd](https://github.com/equinor/ecalc/commit/9422bbd4138c0284d9851c3104edc8a764d53f2d))
* **libecalc.core:** move lower heating value to fuel/diesel sources ([#1936](https://github.com/equinor/ecalc/issues/1936)) ([abec975](https://github.com/equinor/ecalc/commit/abec9754d08d88cfb66c3434bc48c32490abeaa4))
* **libecalc:** merge turbine/generator definitions into performance curves ([#1944](https://github.com/equinor/ecalc/issues/1944)) ([0c30afc](https://github.com/equinor/ecalc/commit/0c30afc8aa8442522be86bb4a2f092da6a9f83e3))
* remove FUEL_GAS_MANIFOLD, use discriminated union for YamlEnergySource ([#1948](https://github.com/equinor/ecalc/issues/1948)) ([3662183](https://github.com/equinor/ecalc/commit/366218347d6e9f34a5817286d524810c2de263b9))
* remove TURBINES/GENERATORS in V5, PERFORMANCE_CURVES available since V5 ([#1946](https://github.com/equinor/ecalc/issues/1946)) ([ccac957](https://github.com/equinor/ecalc/commit/ccac957d018b24ff6e1ac27c808a0a0155bfd1b6))
* support generator model change at timeline events ([#1928](https://github.com/equinor/ecalc/issues/1928)) ([d4f9373](https://github.com/equinor/ecalc/commit/d4f937378b04d31da0a94cd331ee4974a2792cb7))
* validate NextGen method ([37d8e66](https://github.com/equinor/ecalc/commit/37d8e666c7c6ae6c605572a6ec79ca17c994ba3b))


### Bug Fixes

* more strict Compressor sampled ([94db227](https://github.com/equinor/ecalc/commit/94db227420638844e87c251d3e5e56f7b6deafef))


### Documentation

* add COMPRESSOR_SAMPLED converter ([732dc3d](https://github.com/equinor/ecalc/commit/732dc3dabfc0b77c30d748fc725443647fbd4d21))
* add DIESEL_ENGINE and PERFORMANCE_CURVES to nextgen reference model ([#1947](https://github.com/equinor/ecalc/issues/1947)) ([64ab324](https://github.com/equinor/ecalc/commit/64ab324d8f58c45cde4c478ec6091fe0c76b43d6))
* add mechanical efficiency to the NextGen example model ([#1938](https://github.com/equinor/ecalc/issues/1938)) ([1b0026a](https://github.com/equinor/ecalc/commit/1b0026a7ff0cef593404a4d537d47fcd425ea6de))
* generate energy diagram and components in docs [AI Assisted] ([#1935](https://github.com/equinor/ecalc/issues/1935)) ([753a1cf](https://github.com/equinor/ecalc/commit/753a1cf9910001784f370d6329481600d5e1eacf))
* use katex and remove references ([76491fd](https://github.com/equinor/ecalc/commit/76491fd75d02b0488e57996e18e57d1b4e999742))


### Miscellaneous Chores

* bump to yaml v5 and renovate nextgen docs ([#1933](https://github.com/equinor/ecalc/issues/1933)) ([a8a4e59](https://github.com/equinor/ecalc/commit/a8a4e59cb77aebb86befd4e183afc8eaed003e9e))
* docs start script ([43b0296](https://github.com/equinor/ecalc/commit/43b02965bc65dff7d8e2f7b0948af8605d492193))
* generate docs in CI ([3f82fc9](https://github.com/equinor/ecalc/commit/3f82fc9b7450c2f2daac27e891ce7c5181b3ff7e))
* generate example in CI ([26a5b95](https://github.com/equinor/ecalc/commit/26a5b954914b0e8d7da5bfcfb4d16085839ffdfb))
* generate fixtures from code ([#1932](https://github.com/equinor/ecalc/issues/1932)) ([671e32a](https://github.com/equinor/ecalc/commit/671e32a5c3707e642eab355eef9a4e0c7cab50b2))
* only generate examples for latest/current version ([#1939](https://github.com/equinor/ecalc/issues/1939)) ([3b4c4cd](https://github.com/equinor/ecalc/commit/3b4c4cd57f7602da6e5b48b6f7e841a760905e07))
* only update docs for current version by default ([#1937](https://github.com/equinor/ecalc/issues/1937)) ([f37acc3](https://github.com/equinor/ecalc/commit/f37acc38270f432d58fe6c82cf35d4dda799e353))
* show all versions in Yaml changelog ([1016dd8](https://github.com/equinor/ecalc/commit/1016dd82d417655eff6f9a77cb7f29952e3029ef))
* upgrade dependencies for week 47. Auto-generated by devCalc ([#1949](https://github.com/equinor/ecalc/issues/1949)) ([8872075](https://github.com/equinor/ecalc/commit/8872075dc1be8b4b96db7c44c04ee0eac950955f))
* versioned docs ([221f47c](https://github.com/equinor/ecalc/commit/221f47c4fcecbbc8175fff74a1059a1332890426))


### Code Refactoring

* clarify compressor ids in process, energy and equipment domain ([abd2225](https://github.com/equinor/ecalc/commit/abd22256fda17f00b7c570549088ba5e3104714f))
* introduce TimeSeriesProcessUnit classes ([4bd0d26](https://github.com/equinor/ecalc/commit/4bd0d2636df14d933921156e93b97d55ed53551f))
* **libecalc:** remove dead FuelPowerCurve code from sampled compressor ([#1951](https://github.com/equinor/ecalc/issues/1951)) ([c3ab2ed](https://github.com/equinor/ecalc/commit/c3ab2ed0c5b9388ebf034ca517b3823c52aabd73))
* rename pump REQUIRED_DISCHARGE_PRESSURE to OUTLET_PRESSURE ([#1955](https://github.com/equinor/ecalc/issues/1955)) ([56c5629](https://github.com/equinor/ecalc/commit/56c5629e0bedea3d0795bd59d7ecbc735cc01a8f))
* separate mapping classes from process domain ([0ec5796](https://github.com/equinor/ecalc/commit/0ec579645714418abc1e2020e4ebb2d8a6526c08))

## [15.6.0](https://github.com/equinor/ecalc/compare/v15.5.0...v15.6.0) (2026-11-10)


### Features

* add TIMELINE.EVENTS alongside existing events ([#1917](https://github.com/equinor/ecalc/issues/1917)) ([b9883f1](https://github.com/equinor/ecalc/commit/b9883f17d17e41967fc4d99eeb486c7f14e80bf9))
* define compressor models in DEFINITIONS.COMPRESSOR_MODELS ([#1912](https://github.com/equinor/ecalc/issues/1912)) ([bc122d9](https://github.com/equinor/ecalc/commit/bc122d95ba0c9f682ccf9383c07f15da1347e69f))
* implement YamlEditable ([eff798f](https://github.com/equinor/ecalc/commit/eff798f893cf5302be13ced9e0961486ff80c4f3))
* mechanical efficiency per compressor on DRIVE_TRAIN ([#1925](https://github.com/equinor/ecalc/issues/1925)) ([0873106](https://github.com/equinor/ecalc/commit/0873106bc5d7d7b11eb6d3ebd5ccbcc923403b9c))
* remove TARGET and DEFINITIONS.PROCESS_UNITS from process pipelines ([#1922](https://github.com/equinor/ecalc/issues/1922)) ([4c037b9](https://github.com/equinor/ecalc/commit/4c037b9c3af887254a1b2ca3d07ea0de06145ea8))


### Bug Fixes

* **libecalc:** mark feasibility probes accepted only when actually feasible ([#1914](https://github.com/equinor/ecalc/issues/1914)) ([6ebe76d](https://github.com/equinor/ecalc/commit/6ebe76d3c5e1c637783d57edc0cb0747d4623c75))
* rate assignment with overflow in COMMON_STREAM ([#1915](https://github.com/equinor/ecalc/issues/1915)) ([b7cd2a0](https://github.com/equinor/ecalc/commit/b7cd2a0b0acbcb45d2d3644feaecbe5b44f401f2))


### Documentation

* document changes in yaml v4 ([#1918](https://github.com/equinor/ecalc/issues/1918)) ([813fd5c](https://github.com/equinor/ecalc/commit/813fd5c568ccc92fcc3b3d247a81a30699c38747))


### Miscellaneous Chores

* **deps:** bump astral-sh/setup-uv from 10.3.2 to 10.3.3 ([d15e274](https://github.com/equinor/ecalc/commit/d15e2746ce63ec760c1ba56396840963945cc9f5))
* **deps:** bump zizmorcore/zizmor-action from 0.8.0 to 0.8.1 ([b98d6d4](https://github.com/equinor/ecalc/commit/b98d6d4bf82946097616bc2627aed76fdc939dd3))
* move YAML schema change guidance into scoped instructions and a skill ([#1927](https://github.com/equinor/ecalc/issues/1927)) ([d4930cb](https://github.com/equinor/ecalc/commit/d4930cbd02c53cb9ed8c9f7ebe7603b3deb199f5))
* support replaced by in yaml ([#1926](https://github.com/equinor/ecalc/issues/1926)) ([d0639a6](https://github.com/equinor/ecalc/commit/d0639a69a0aa117335f3a16a72e710e713120ad6))
* upgrade dependencies for week 46. Auto-generated by devCalc ([#1924](https://github.com/equinor/ecalc/issues/1924)) ([b0eac70](https://github.com/equinor/ecalc/commit/b0eac704a802d506efbfeb990c3bb241d9651a0c))


### Code Refactoring

* common EquipmentID and clarify id naming ([da5a406](https://github.com/equinor/ecalc/commit/da5a4066676bec995599363846af4f55bad11b39))


### Tests

* separate tests for legacy and nextgen ([#1919](https://github.com/equinor/ecalc/issues/1919)) ([b9e6811](https://github.com/equinor/ecalc/commit/b9e681137613f6da282a6c727e22edbed8220683))

## [15.5.0](https://github.com/equinor/ecalc/compare/v15.4.0...v15.5.0) (2026-11-03)


### Features

* add dates in VARIABLES and ECALC_EVENTS to time vector ([#1908](https://github.com/equinor/ecalc/issues/1908)) ([a5665a8](https://github.com/equinor/ecalc/commit/a5665a8a60568278e8fbeccec250b2fed2bf45c8))
* add ECALC_EVENTS start dates to process time vector ([#1899](https://github.com/equinor/ecalc/issues/1899)) ([3b75783](https://github.com/equinor/ecalc/commit/3b75783c55632f742d6682686527ed55ec2ec9e8))
* add ENERGY_EVENTS catalog mirroring PROCESS_EVENTS ([#1904](https://github.com/equinor/ecalc/issues/1904)) ([1924266](https://github.com/equinor/ecalc/commit/1924266e8fa9c059d32747bab49a0761b6a16b24))
* add top-level compressors shared by process and energy ([#1897](https://github.com/equinor/ecalc/issues/1897)) ([c3299fb](https://github.com/equinor/ecalc/commit/c3299fb16948a535fb56474b9ed2c4ee2b2f047d))
* allow generators to be fed by a diesel source ([#1903](https://github.com/equinor/ecalc/issues/1903)) ([de9d807](https://github.com/equinor/ecalc/commit/de9d807f32b4500836804b29d528a789022bbc9a))
* handle individual compressors in energy ([#1891](https://github.com/equinor/ecalc/issues/1891)) ([738e561](https://github.com/equinor/ecalc/commit/738e56175599ac81b446b5544414f7e6010c21c6))
* introduce versioning to yaml models ([43a8798](https://github.com/equinor/ecalc/commit/43a87980ad45287e424c09c91b57ddcca73fe90a))
* **libecalc:** LOAD and RATE can be a curve lookup on power/rate consumers ([#1895](https://github.com/equinor/ecalc/issues/1895)) ([d29fcd7](https://github.com/equinor/ecalc/commit/d29fcd7f22e8b0c4c7323076bc13b5caaee61a08))
* list compressors on top-level shafts ([#1901](https://github.com/equinor/ecalc/issues/1901)) ([1f51b88](https://github.com/equinor/ecalc/commit/1f51b8848657ff2e01dbd16a95d8f7acc6cb1389))
* support time series with different time vectors in NextGen ([#1893](https://github.com/equinor/ecalc/issues/1893)) ([fa57dd4](https://github.com/equinor/ecalc/commit/fa57dd4d9a265de933ebd2f20c92cec4151022f4))


### Bug Fixes

* **libecalc.expression:** traverse curve-typed BaseModel values when collecting expressions ([#1911](https://github.com/equinor/ecalc/issues/1911)) ([b880dbf](https://github.com/equinor/ecalc/commit/b880dbf101ae2cddf57115bbdb509b8cbeee3bbf))
* validate CHANGE_TARGET of REBUNDLE pipeline events ([#1910](https://github.com/equinor/ecalc/issues/1910)) ([5515efd](https://github.com/equinor/ecalc/commit/5515efdf4406dc51a08ef561b95228c25a019222))


### Documentation

* regenerate energy/process reference from current schema ([#1896](https://github.com/equinor/ecalc/issues/1896)) ([16542a3](https://github.com/equinor/ecalc/commit/16542a39f3b15db59d85dee13f0e7c177508b712))


### Miscellaneous Chores

* add yaml v3 to create yaml changelog ([#1906](https://github.com/equinor/ecalc/issues/1906)) ([f964c08](https://github.com/equinor/ecalc/commit/f964c08707f098ae100151c1e8ed971291157e0b))
* **deps:** bump astral-sh/setup-uv from 10.3.0 to 10.3.1 ([9870837](https://github.com/equinor/ecalc/commit/98708373d2623018fba23529f47729725803f3bf))
* **deps:** bump astral-sh/setup-uv from 10.3.1 to 10.3.2 ([b74dc5c](https://github.com/equinor/ecalc/commit/b74dc5c44efadd1a33157a7401df4f9d4ea46281))
* **deps:** bump pypa/gh-action-pypi-publish from 1.14.2 to 1.14.3 ([09a51e4](https://github.com/equinor/ecalc/commit/09a51e441954b34839a36c08b836941c57621114))
* **deps:** bump zizmorcore/zizmor-action from 0.6.4 to 0.7.1 ([59c0cac](https://github.com/equinor/ecalc/commit/59c0cac94dde20dfd1923bf200276cf32a1f249b))
* **deps:** bump zizmorcore/zizmor-action from 0.7.1 to 0.8.0 ([54fdb09](https://github.com/equinor/ecalc/commit/54fdb0971cb68b3cf8f833e6e08008e2494477cb))
* upgrade dependencies for week 45. Auto-generated by devCalc ([#1907](https://github.com/equinor/ecalc/issues/1907)) ([e9727b3](https://github.com/equinor/ecalc/commit/e9727b311b5ed9b446ee05f1317cda31b3cb136c))

## [15.4.0](https://github.com/equinor/ecalc/compare/v15.3.0...v15.4.0) (2026-10-27)


### Features

* add DriveTrain energy unit with mechanical efficiency ([#1886](https://github.com/equinor/ecalc/issues/1886)) ([b4b020a](https://github.com/equinor/ecalc/commit/b4b020ac4ee13ec1cb582d2548f3895ac6ae39fc))
* add generator definitions to DEFINITIONS ([#1879](https://github.com/equinor/ecalc/issues/1879)) ([0238d6e](https://github.com/equinor/ecalc/commit/0238d6e39f1ac7329a79ba7691599632c397adbf))
* add generator fuel model ([#1878](https://github.com/equinor/ecalc/issues/1878)) ([637020c](https://github.com/equinor/ecalc/commit/637020caeb59410ff2480c3060950ccd7d0e9875))
* **libecalc:** keep fuel model on gas turbine and generator factories ([#1883](https://github.com/equinor/ecalc/issues/1883)) ([6baf678](https://github.com/equinor/ecalc/commit/6baf6785e800d31772905b439622572144da8eae))
* **libecalc:** map GAS_TURBINE fuel from an inline turbine model ([#1858](https://github.com/equinor/ecalc/issues/1858)) ([7ce8a05](https://github.com/equinor/ecalc/commit/7ce8a057274e3aeb1ba8a2e17b8200f27561ecc2))
* **libecalc:** map generator fuel from an inline generator model ([#1880](https://github.com/equinor/ecalc/issues/1880)) ([50022d3](https://github.com/equinor/ecalc/commit/50022d38a5158da5479f8129bd2baf2d1bed5787))
* resolve GAS_TURBINE/GENERATOR models from DEFINITIONS ([#1882](https://github.com/equinor/ecalc/issues/1882)) ([896b370](https://github.com/equinor/ecalc/commit/896b370cc8e888b474a7c231bc9412240fda0b85))


### Bug Fixes

* add individual ASV recirculation directly in front of the compressor ([#1884](https://github.com/equinor/ecalc/issues/1884)) ([e815c9c](https://github.com/equinor/ecalc/commit/e815c9cd98a5e478150118ec63cb896da601b598))
* **libecalc.core:** remove all liquid phases in liquid remover using a multiphase flash ([#1871](https://github.com/equinor/ecalc/issues/1871)) ([d8c5b6e](https://github.com/equinor/ecalc/commit/d8c5b6efb9fb67da3dcc10aa055d3bf18c2bc8c1))
* **libecalc.fixtures:** add model to with_gas_turbine builder ([87bf364](https://github.com/equinor/ecalc/commit/87bf36420909f1b8e3fe0afb8a6abdb940ba5632))


### Documentation

* add dark code block theme matching site dark mode ([db080cb](https://github.com/equinor/ecalc/commit/db080cbb0d6ff4b34c57bb88d4f3d5fa1209438e))
* add DEFINITIONS to energy reference ([7818e38](https://github.com/equinor/ecalc/commit/7818e382bc4d60337b1ec62fda6f74016ba1091b))
* add energy examples ([a97cf06](https://github.com/equinor/ecalc/commit/a97cf06e630588c7be4a852a9ea549c52ddb4cbf))
* add events to process reference ([60174e5](https://github.com/equinor/ecalc/commit/60174e5f516dfcbb94cafc502b9a5ca471774b78))
* add indent guides to yaml examples in process and energy reference ([3bab564](https://github.com/equinor/ecalc/commit/3bab564861e6b5d434311b8b4df98f36f737a12b))


### Miscellaneous Chores

* energy drive train mapping ([9425cb1](https://github.com/equinor/ecalc/commit/9425cb11d0f583e9d46c13392d44ff304f2686d9))
* require shaft and name for compressor process unit instance ([c440f93](https://github.com/equinor/ecalc/commit/c440f93b93fdbf21577dcadcbd91d0ad00b418bb))
* restrict inlet stream to only be stream day ([#1889](https://github.com/equinor/ecalc/issues/1889)) ([68b4d85](https://github.com/equinor/ecalc/commit/68b4d85c0a6125feebc9afb94b3b56f7d2d3fd9c))
* stop tracking generated ecalc_json_schema.json ([#1887](https://github.com/equinor/ecalc/issues/1887)) ([169f4bd](https://github.com/equinor/ecalc/commit/169f4bda3819bfaf809f237567b070119a18ade4))
* upgrade dependencies for week 44. Auto-generated by devCalc ([#1888](https://github.com/equinor/ecalc/issues/1888)) ([7438d21](https://github.com/equinor/ecalc/commit/7438d21ddce35de1e3cd5c86dfd6c57df196e1ea))


### Code Refactoring

* **libecalc:** rename GENERATOR_SET to GENERATOR in the energy network domain ([#1881](https://github.com/equinor/ecalc/issues/1881)) ([a993a84](https://github.com/equinor/ecalc/commit/a993a84eddaa3cd01e9c2a6d42552f5458a879c1))

## [15.3.0](https://github.com/equinor/ecalc/compare/v15.2.0...v15.3.0) (2026-10-19)


### Features

* add top-level shafts and process unit references ([#1822](https://github.com/equinor/ecalc/issues/1822)) ([390a3d6](https://github.com/equinor/ecalc/commit/390a3d6a5be5a40ab01420b94d454df9588287ba))


### Bug Fixes

* remove info from handler call to supportp ydantic 2.14 ([#1870](https://github.com/equinor/ecalc/issues/1870)) ([a516a4e](https://github.com/equinor/ecalc/commit/a516a4e3c8e9fada6c52e77a42ef54aede35a182))


### Documentation

* update process and energy reference ([a5793f1](https://github.com/equinor/ecalc/commit/a5793f18fedb4c8c05c93da4c7671a712f050b1d))


### Miscellaneous Chores

* **deps:** bump actions/download-artifact from 8.0.1 to 8.0.2 ([af5bd77](https://github.com/equinor/ecalc/commit/af5bd77d8041c6af9c9daab30d68c453400346a9))
* **deps:** bump actions/setup-node from 7.0.0 to 7.1.0 ([cc1a689](https://github.com/equinor/ecalc/commit/cc1a68936f8bf6680e4ef4ef9e1a47f43178cd57))
* **deps:** bump actions/upload-artifact from 7.0.1 to 7.0.2 ([7500890](https://github.com/equinor/ecalc/commit/75008909cba76621d67f73d981431dc91a109870))
* **deps:** bump astral-sh/setup-uv from 10.2.0 to 10.3.0 ([cde2954](https://github.com/equinor/ecalc/commit/cde295444967a31954c2c5ae7af3f0e99d0d4bb5))
* **devcalc:** update pre-commit hooks ([#1819](https://github.com/equinor/ecalc/issues/1819)) ([91f7986](https://github.com/equinor/ecalc/commit/91f79867ad894479e94b6b6cc86eaa774e998a36))
* separate drive train from mechanical consumer ([57659bd](https://github.com/equinor/ecalc/commit/57659bd133aca0c9065bfa56331efbd7223af444))
* update basedpyright and fix types ([0b76453](https://github.com/equinor/ecalc/commit/0b764531d9383dadcbe3b187fc44360063bc6baf))
* upgrade dependencies for week 43. Auto-generated by devCalc ([745316e](https://github.com/equinor/ecalc/commit/745316e283d3643ef3c63ff4b8b20783f591d558))

## [15.2.0](https://github.com/equinor/ecalc/compare/v15.1.0...v15.2.0) (2026-10-13)


### Features

* add turbine definitions to DEFINITIONS ([#1838](https://github.com/equinor/ecalc/issues/1838)) ([030e4d1](https://github.com/equinor/ecalc/commit/030e4d136cb3a815b5f3c9d0e69012aac1ff97c1))
* add turbine fuel model ([#1839](https://github.com/equinor/ecalc/issues/1839)) ([f3af21d](https://github.com/equinor/ecalc/commit/f3af21d78acfe7ebb7c1e69846c6e00ecb30347c))
* **libecalc:** reject capacity of wrong energy type ([#1855](https://github.com/equinor/ecalc/issues/1855)) ([e59026a](https://github.com/equinor/ecalc/commit/e59026a003ad4ef8ec0effbbd4ff686d8896b836))


### Bug Fixes

* reject non-finite energy values ([#1845](https://github.com/equinor/ecalc/issues/1845)) ([217cb00](https://github.com/equinor/ecalc/commit/217cb002fbf2a15e10d73c2b4e8e134973f525f0))
* support END changes in process simulations ([#1837](https://github.com/equinor/ecalc/issues/1837)) ([bf06ad4](https://github.com/equinor/ecalc/commit/bf06ad4a78599d59bc067ed552fd1cab0065b950))
* update docusaurus due to vulnerabilities ([#1844](https://github.com/equinor/ecalc/issues/1844)) ([#1854](https://github.com/equinor/ecalc/issues/1854)) ([20e78fc](https://github.com/equinor/ecalc/commit/20e78fcd81be55db4466e10e2358343f27668e72))


### Miscellaneous Chores

* **deps:** bump the npm_and_yarn group across 1 directory with 2 updates ([#1840](https://github.com/equinor/ecalc/issues/1840)) ([bc72f97](https://github.com/equinor/ecalc/commit/bc72f97fa5e6aab37d83cbf407060acbcfcee2a3))
* limit pipelines to only be used in one sim ([#1857](https://github.com/equinor/ecalc/issues/1857)) ([d9dd82b](https://github.com/equinor/ecalc/commit/d9dd82b133b8045bda379ccc29ef3ce3b99a3acd))


### Code Refactoring

* **libecalc:** remove unused capacity from Consumer ([#1856](https://github.com/equinor/ecalc/issues/1856)) ([ae7eda4](https://github.com/equinor/ecalc/commit/ae7eda4792771b4525a70f3b767dcf827e7bbcd0))


### Continuous Integration

* fetch correct libecalc version/branch ([#1850](https://github.com/equinor/ecalc/issues/1850)) ([e6118b5](https://github.com/equinor/ecalc/commit/e6118b54f1956873246cc5cac66963976445b8de))
* fix release please target branch ([#1846](https://github.com/equinor/ecalc/issues/1846)) ([a19789b](https://github.com/equinor/ecalc/commit/a19789bc085ce94801b74e6381b2df1778c796d9))

## [15.1.0](https://github.com/equinor/ecalc/compare/v15.0.2...v15.1.0) (2026-10-05)


### Bug Fixes

* match stream distribution inputs to process targets ([#1827](https://github.com/equinor/ecalc/issues/1827)) ([2a4cd37](https://github.com/equinor/ecalc/commit/2a4cd3757b5efae5a1ae372594825d9f690f02d2))
* report chart error values in the units given in the file and mark the row ([#1830](https://github.com/equinor/ecalc/issues/1830)) ([fd3468a](https://github.com/equinor/ecalc/commit/fd3468aba385adf59862b1bf79d983af29a94277))


### Documentation

* add changelog for v14 and v15 ([#1834](https://github.com/equinor/ecalc/issues/1834)) ([8e72d28](https://github.com/equinor/ecalc/commit/8e72d282f9fb7a58b9157be0ebf5885434fae78d))


### Miscellaneous Chores

* attempt to fix release-please versioning ([#1833](https://github.com/equinor/ecalc/issues/1833)) ([975bf7f](https://github.com/equinor/ecalc/commit/975bf7f8818e857af77cdaabcc515ac1de453973))


### Code Refactoring

* move chart and compressor thermodynamics code to libecalc.process ([#1836](https://github.com/equinor/ecalc/issues/1836)) ([2643df1](https://github.com/equinor/ecalc/commit/2643df1bf310807c18d59224d696bcf92c856fcb))
* move GenericFromDesignPointChartData to the domain ([#1832](https://github.com/equinor/ecalc/issues/1832)) ([4617fff](https://github.com/equinor/ecalc/commit/4617fff2ea21622c4ec16ffa0841765b9f4d43a7))
* separate chart data from YAML parsing ([#1835](https://github.com/equinor/ecalc/issues/1835)) ([d6da433](https://github.com/equinor/ecalc/commit/d6da433b5a76c3a597efa869b262f39ae4fe17a2))

## [15.0.2](https://github.com/equinor/ecalc/compare/v15.0.1...v15.0.2) (2026-09-30)


### Miscellaneous Chores

* signature change to covariant sequence instead of list ([#1825](https://github.com/equinor/ecalc/issues/1825)) ([26067a7](https://github.com/equinor/ecalc/commit/26067a70caf61b65dc77310d838e3a99822b16b6))

## [15.0.1](https://github.com/equinor/ecalc/compare/v15.0.0...v15.0.1) (2026-09-29)


### Miscellaneous Chores

* require demand and return periods for energy ([7ea5e9c](https://github.com/equinor/ecalc/commit/7ea5e9cb8ec156650a512fde98b796c38129d651))

## [15.0.0](https://github.com/equinor/ecalc/compare/v14.0.0...v15.0.0) (2026-09-29)


### ⚠ BREAKING CHANGES

* require strictly decreasing chart head ([#1754](https://github.com/equinor/ecalc/issues/1754))

### Features

* add convex-hull-extrapolating sampled compressor energy model ([#1788](https://github.com/equinor/ecalc/issues/1788)) ([63761fc](https://github.com/equinor/ecalc/commit/63761fc7a8177bf242537903ddfc9f6edcd801f1))
* energy capacity expressions ([#1794](https://github.com/equinor/ecalc/issues/1794)) ([0dd43c9](https://github.com/equinor/ecalc/commit/0dd43c90ff96a81472cf2f2eadb2ab18e777fdcf))
* expand a COMPRESSOR_SAMPLED unit into consumer and turbine node specs ([#1800](https://github.com/equinor/ecalc/issues/1800)) ([547eaaa](https://github.com/equinor/ecalc/commit/547eaaa73a970804a94b0a00cc1bec21cc8714cc))
* **libecalc:** allocate junction demand across multiple inputs ([#1772](https://github.com/equinor/ecalc/issues/1772)) ([d2659e1](https://github.com/equinor/ecalc/commit/d2659e19ecc023e4e6c36388a53bfdfc5557db38))
* **libecalc:** evaluate junctions through factories with per-input dispatch limits ([#1802](https://github.com/equinor/ecalc/issues/1802)) ([5bfaa4c](https://github.com/equinor/ecalc/commit/5bfaa4cd12db150b5cd12ba5900f7ef706d9057c))
* report energy capacity failures ([#1785](https://github.com/equinor/ecalc/issues/1785)) ([aa57377](https://github.com/equinor/ecalc/commit/aa57377ec00288546f74e8109efa0f9fa1611844))
* wire COMPRESSOR_SAMPLED units into the energy network ([#1808](https://github.com/equinor/ecalc/issues/1808)) ([8a20193](https://github.com/equinor/ecalc/commit/8a201932b270dc3fa53c3d2b273fbe40b2804d9e))


### Bug Fixes

* require strictly decreasing chart head ([#1754](https://github.com/equinor/ecalc/issues/1754)) ([d31b8e9](https://github.com/equinor/ecalc/commit/d31b8e9ac039d27fe3edb35b891fedbd004af7ad))
* use relative tolerance in FloatConstraint ([f74616e](https://github.com/equinor/ecalc/commit/f74616edaf0f3da6d9ec714a887c7c63296f439d))


### Documentation

* correct v14 chart validation changelog ([#1783](https://github.com/equinor/ecalc/issues/1783)) ([cff093e](https://github.com/equinor/ecalc/commit/cff093efa8b326f79f78c353f8e84c03d7c067bd))
* energy reference ([#1787](https://github.com/equinor/ecalc/issues/1787)) ([03dd4ab](https://github.com/equinor/ecalc/commit/03dd4ab47e1bf41467a423d3016d61d308988330))


### Miscellaneous Chores

* add get_input_energy_type ([8d1e31b](https://github.com/equinor/ecalc/commit/8d1e31b90445d1ec6e893ab4c7d8db2acf148654))
* **deps:** bump astral-sh/setup-uv from 10.0.1 to 10.1.0 ([f3a040d](https://github.com/equinor/ecalc/commit/f3a040dab57292bc614a31c4bfc01daeedae14cd))
* **deps:** bump astral-sh/setup-uv from 10.1.0 to 10.2.0 ([1606aa5](https://github.com/equinor/ecalc/commit/1606aa5b538e300974dd1e32485cdb43f6e6e39e))
* **deps:** bump zizmorcore/zizmor-action from 0.6.3 to 0.6.4 ([12d3d82](https://github.com/equinor/ecalc/commit/12d3d82a252a7f6680812dd0f2d66ab10e89dd1f))
* download neqsim jar ([7c018f7](https://github.com/equinor/ecalc/commit/7c018f731d8ede2e536b208bee89e9fa5756b740))
* remove energy specific junction implementations ([c859d41](https://github.com/equinor/ecalc/commit/c859d41b19d85f1bdf4c8f6f8f22acd2324d3cdd))
* upgrade dependencies for week 39. Auto-generated by devCalc ([#1798](https://github.com/equinor/ecalc/issues/1798)) ([ff3abc7](https://github.com/equinor/ecalc/commit/ff3abc7858f03075f9b2fa2d6121308c48f1c744))
* upgrade dependencies for week 40. Auto-generated by devCalc ([e2ad930](https://github.com/equinor/ecalc/commit/e2ad9304d47c1f31b7270091d1b42ff4b4f1c220))


### Code Refactoring

* energy network simulation ([44d6dc1](https://github.com/equinor/ecalc/commit/44d6dc16460fc8f55c4a4aabdde4161cc9180dd7))
* **libecalc:** collapse Consumer into one concrete class with TimeSeriesDemand strategy ([#1805](https://github.com/equinor/ecalc/issues/1805)) ([55a2007](https://github.com/equinor/ecalc/commit/55a20076ee5b86e01816018d0f64b8bf1007b9c2))
* **libecalc:** collapse Source subclasses into one class ([#1812](https://github.com/equinor/ecalc/issues/1812)) ([98c64d0](https://github.com/equinor/ecalc/commit/98c64d04122b074ee9f9dc36de95126ad9bbe213))
* **libecalc:** make TimeSeriesEnergyUnit an Entity instead of a dataclass ([#1807](https://github.com/equinor/ecalc/issues/1807)) ([b919242](https://github.com/equinor/ecalc/commit/b9192424d94d0a5a6ac2acfd3b7a4ba2aee91905))
* move capacity and feasibility to network evaluation ([#1778](https://github.com/equinor/ecalc/issues/1778)) ([8706ca3](https://github.com/equinor/ecalc/commit/8706ca35cdd60e46c508f847cdb00736adfca2a9))
* rename energy network topology ([#1784](https://github.com/equinor/ecalc/issues/1784)) ([a2e56bc](https://github.com/equinor/ecalc/commit/a2e56bc78c5094fe499088a7e88f07950d346c76))


### Continuous Integration

* correctly determine and set versioning strategy ([#1786](https://github.com/equinor/ecalc/issues/1786)) ([273dc03](https://github.com/equinor/ecalc/commit/273dc03bedd72da667ff04ebe4ccdd6fc37e79ba))

## [14.0.0](https://github.com/equinor/ecalc/compare/v13.12.1...v14.0.0) (2026-09-11)


### Features

* add energy network ([#1740](https://github.com/equinor/ecalc/issues/1740)) ([7401094](https://github.com/equinor/ecalc/commit/74010943ff9ba51539ce164baeb55ab168968d85))
* add energy network evaluation ([#1775](https://github.com/equinor/ecalc/issues/1775)) ([4c7879d](https://github.com/equinor/ecalc/commit/4c7879dac588e198e45ef344b56ea6b13e846a2e))
* calculate energy directly in EnergyNetwork ([#1748](https://github.com/equinor/ecalc/issues/1748)) ([c691f67](https://github.com/equinor/ecalc/commit/c691f67d3204b1a1c931dbe2af2ba5f771e6d727))
* **libecalc:** add energy domain ABCs with type-safe demand types ([#1728](https://github.com/equinor/ecalc/issues/1728)) ([a6d9773](https://github.com/equinor/ecalc/commit/a6d97738694fe4587a00dfe06bca43430031c64e))
* **libecalc:** add energy network YAML types with example and tests ([#1753](https://github.com/equinor/ecalc/issues/1753)) ([7b9b2d8](https://github.com/equinor/ecalc/commit/7b9b2d8f2e0cec35b75aa8282af32b32d6ccbb1a))
* **libecalc:** add energy unit implementations ([#1734](https://github.com/equinor/ecalc/issues/1734)) ([ac8dc96](https://github.com/equinor/ecalc/commit/ac8dc968f1ac345f65a1658072d51ae9c9a5d899))
* **libecalc:** add EnergyUnitId with Entity pattern ([#1739](https://github.com/equinor/ecalc/issues/1739)) ([93bff38](https://github.com/equinor/ecalc/commit/93bff383b698d278e9ba3eb19cedff8a50ffedbc))
* remove generics from energy domain, rename Demand to Energy ([#1743](https://github.com/equinor/ecalc/issues/1743)) ([9b47062](https://github.com/equinor/ecalc/commit/9b470626f69d099ced1311589d125d1b98c190f5))


### Bug Fixes

* error message for missing chart headers ([7515e26](https://github.com/equinor/ecalc/commit/7515e2616ae3b5bdadce64e95a1af2b81800431f))
* error message when comparing results ([e5de9b5](https://github.com/equinor/ecalc/commit/e5de9b5bd62bf2fa66e97f5739fc4fd3223fb998))
* **libecalc:** bound pump head to the chart envelope ([#1750](https://github.com/equinor/ecalc/issues/1750)) ([6a48d01](https://github.com/equinor/ecalc/commit/6a48d01e7fdf15e57dacff62d463f0f0c4251d68))
* **libecalc:** give each energy role check a single definition ([#1768](https://github.com/equinor/ecalc/issues/1768)) ([124cb6b](https://github.com/equinor/ecalc/commit/124cb6b74e64d7f8530bc6556880eaf1e1616e25))
* **libecalc:** import EnergyUnit in the energy network mapper ([#1773](https://github.com/equinor/ecalc/issues/1773)) ([01d0069](https://github.com/equinor/ecalc/commit/01d006930a4331a86588edc11794657bbea1ddf9))
* provide resource context when invalid chart from resource ([0968813](https://github.com/equinor/ecalc/commit/0968813d3e69da8a2843050c3da11e6f3eb366f5))


### Documentation

* generate process reference ([31ece39](https://github.com/equinor/ecalc/commit/31ece39a52ea85f542c2dadee4af089b1257c9f3))
* link to definitions instead of repeating ([90dba0f](https://github.com/equinor/ecalc/commit/90dba0f26fb55e761443a4f5519ac0c7aac54796))
* update process reference description ([2bffd8f](https://github.com/equinor/ecalc/commit/2bffd8f840b184c027794d78e71d99158fb087b5))


### Miscellaneous Chores

* add connection id ([e1bb47b](https://github.com/equinor/ecalc/commit/e1bb47b6f18f7eb5552f4c785a7e39806e2e06cb))
* add context to logger message in validation ([#1738](https://github.com/equinor/ecalc/issues/1738)) ([82c6f82](https://github.com/equinor/ecalc/commit/82c6f8285c4e8d0f0285dfd0b401eb70f7968dea))
* add energy network id ([0d570ab](https://github.com/equinor/ecalc/commit/0d570ab351a12e3337a47c538d75901aceeb9230))
* check for duplicate connections ([6d1f79a](https://github.com/equinor/ecalc/commit/6d1f79a4cf873f536e15e0d5fd7e01e800ae5cd0))
* check for stale PRs ([c4f10b5](https://github.com/equinor/ecalc/commit/c4f10b5ebf03d44b8578f6cff83ed1516be29028))
* connection centric energy propagation ([6018d7f](https://github.com/equinor/ecalc/commit/6018d7fa78e4ae9e6ebdbe8037fb775987c31c8a))
* **deps:** bump astral-sh/setup-uv from 9.0.0 to 10.0.1 ([e9dbb57](https://github.com/equinor/ecalc/commit/e9dbb57df1798d601fb5db654cf384f89ff80b77))
* **deps:** bump zizmorcore/zizmor-action from 0.6.2 to 0.6.3 ([6058dcd](https://github.com/equinor/ecalc/commit/6058dcd40a7447bd8e3f4dcada1f734d3219c178))
* improve error messages for invalid definitions ([e6bcc93](https://github.com/equinor/ecalc/commit/e6bcc933ddad6bc70230b779b08dcc50f638c25f))
* improve invalid instance reference error messages ([827f93b](https://github.com/equinor/ecalc/commit/827f93b68e3fbf50148ae70c4c607e2bb864faf2))
* map energy network ([e809c6f](https://github.com/equinor/ecalc/commit/e809c6f49fa1658d14ac1a9e6e34ba7e60fc3b46))
* map energy units, expressions and implement get_energy ([7ea83c2](https://github.com/equinor/ecalc/commit/7ea83c2f316e6b9611075d98c8468e6e7fc4ed48))
* only pass EnergyUnit to network ([ace4c1e](https://github.com/equinor/ecalc/commit/ace4c1eeb894699a0882ede6f4a7fa70cd5eb195))
* topology only energy network ([039ef27](https://github.com/equinor/ecalc/commit/039ef279ca17e4b17b057b0341c0f2a3d3f0f41b))
* update baseline ([071af2e](https://github.com/equinor/ecalc/commit/071af2ee99ec5b3a5620e68a4872495142652e26))
* upgrade dependencies for week 36. Auto-generated by devCalc ([7d1e239](https://github.com/equinor/ecalc/commit/7d1e239b7a58c5ef28f61f940b7a90586f1ce7ed))


### Code Refactoring

* align energy network YAML type names ([#1765](https://github.com/equinor/ecalc/issues/1765)) ([1ce4387](https://github.com/equinor/ecalc/commit/1ce4387bf6a7fa077047b083a04b4096264c3828))
* consolidate consumers by input energy type ([#1764](https://github.com/equinor/ecalc/issues/1764)) ([62b8fb6](https://github.com/equinor/ecalc/commit/62b8fb654899f97c9708a1a8f5906243493f0f7c))
* **libecalc:** drop Provider abstraction layer ([#1763](https://github.com/equinor/ecalc/issues/1763)) ([176a005](https://github.com/equinor/ecalc/commit/176a00507ac468e384daf1f211a27737433ee108))
* **libecalc:** move id/name storage into EnergyUnit base class ([a3e7543](https://github.com/equinor/ecalc/commit/a3e7543baebd5a2600acab1f8cd365207824850b))
* **libecalc:** remove unused pump LiquidStreamPropagator ([#1749](https://github.com/equinor/ecalc/issues/1749)) ([13b8859](https://github.com/equinor/ecalc/commit/13b885901c051c430c11ac16960366298ecf83ee))
* move core results into domain.infrastructure ([3733dda](https://github.com/equinor/ecalc/commit/3733ddaa79ee3f7ac36c230a6780259043ac5045))
* move energy type contract to EnergyUnit ([#1771](https://github.com/equinor/ecalc/issues/1771)) ([36d1302](https://github.com/equinor/ecalc/commit/36d13026344f0f7811cf1e2afd8bb7e7429a3563))
* remove consumer state and duplicate energy calculations ([#1776](https://github.com/equinor/ecalc/issues/1776)) ([522b717](https://github.com/equinor/ecalc/commit/522b7176319f27b4a20ab186178e09f40b8df97a))
* transport is not a converter ([a5f545c](https://github.com/equinor/ecalc/commit/a5f545c58302ec7564308fd09e6004ccecbc3e68))


### Continuous Integration

* ad-hoc run release-please with npx ([#1744](https://github.com/equinor/ecalc/issues/1744)) ([576d997](https://github.com/equinor/ecalc/commit/576d9970cf4716ac755c98d72c2f49eb65d0b9ac))
* bump minor by default instead ([#1747](https://github.com/equinor/ecalc/issues/1747)) ([5b36d3e](https://github.com/equinor/ecalc/commit/5b36d3e0438ff733ced1b6e102add6833361974b))
* fast-track for hotfixes ([#1736](https://github.com/equinor/ecalc/issues/1736)) ([0d52237](https://github.com/equinor/ecalc/commit/0d5223728aaea78bd93860481e59af8044bf35cf))
* handle dry-run release-please gracefully in publish ([#1746](https://github.com/equinor/ecalc/issues/1746)) ([b80d635](https://github.com/equinor/ecalc/commit/b80d635bf9d2dc8dab3045ccc0ce11f6cb911f4f))
* need to explicitly set gh token for release-please cli ([#1745](https://github.com/equinor/ecalc/issues/1745)) ([f3978e4](https://github.com/equinor/ecalc/commit/f3978e46d8ab16450e82fc9646ff1e7facc932c5))

## [13.12.1](https://github.com/equinor/ecalc/compare/v13.12.0...v13.12.1) (2026-08-25)


### Bug Fixes

* pfs cols should not be included for mobile units ([#1731](https://github.com/equinor/ecalc/issues/1731)) ([2ad0084](https://github.com/equinor/ecalc/commit/2ad00843071c950fca8bfcedbf5625d95e684d0e))
* skip power from shore for stp as well ([#1732](https://github.com/equinor/ecalc/issues/1732)) ([c48b914](https://github.com/equinor/ecalc/commit/c48b914aed8c0007872ccfa06c2e1b4f79a36d95))


### Documentation

* add changelog for v13.12 ([#1729](https://github.com/equinor/ecalc/issues/1729)) ([4d7a343](https://github.com/equinor/ecalc/commit/4d7a34330d63ff031acc1371c947378d89d365c4))


### Miscellaneous Chores

* per process simulation expression evaluator ([1ac2e57](https://github.com/equinor/ecalc/commit/1ac2e5716cb0d896311c53ddb52cb0ec77caaa7a))
* resolve stuff ([fa6a31e](https://github.com/equinor/ecalc/commit/fa6a31efb8e32d863e7479d64a3655c76accedf8))


### Tests

* add test fpr VariablesGraph ([060fb01](https://github.com/equinor/ecalc/commit/060fb01b1a7a4b58738460fbb51e06fc06b55954))
* add tests for StrictExpressionEvaluator ([352facb](https://github.com/equinor/ecalc/commit/352facb25ee1d0fd8c9ed63a32f10ebb0e7164d3))

## [13.12.0](https://github.com/equinor/ecalc/compare/v13.11.0...v13.12.0) (2026-08-21)


### Features

* add reusable fluid definitions for process simulations ([#1720](https://github.com/equinor/ecalc/issues/1720)) ([012a438](https://github.com/equinor/ecalc/commit/012a438791f197ad2bf51f6c8cb3c714e711a4b0))


### Bug Fixes

* clarify difference between instance and definition references ([faec744](https://github.com/equinor/ecalc/commit/faec744a2588ad193d553881dab9b2abdd05745a))
* error message when no overlapping periods ([#1723](https://github.com/equinor/ecalc/issues/1723)) ([1ae64c7](https://github.com/equinor/ecalc/commit/1ae64c781f2e1557bf2d78da0d099d1a4b5e3fef))
* prevent infinite loop in common ASV single-speed solver ([#1721](https://github.com/equinor/ecalc/issues/1721)) ([941a571](https://github.com/equinor/ecalc/commit/941a5711a9cac1f42412a2c8b96e9a88158eb943))
* validate pressures before computing pressure ratios in simplified train ([#1719](https://github.com/equinor/ecalc/issues/1719)) ([ef8a085](https://github.com/equinor/ecalc/commit/ef8a0859085545befa4d1e18a0ef3a613e9aeb68))


### Documentation

* add changelogs for v13.4 through v13.11 ([#1724](https://github.com/equinor/ecalc/issues/1724)) ([2e87aa7](https://github.com/equinor/ecalc/commit/2e87aa7c02b0d9a9e58e72fb7c991f4ed37c4cfc))


### Miscellaneous Chores

* add definition resolver ([da4cd0f](https://github.com/equinor/ecalc/commit/da4cd0fd123d103adc6e9ca954cbf0bcec047a70))
* add yaml definitions ([cbe4ad0](https://github.com/equinor/ecalc/commit/cbe4ad01bd0c23f2648756fdd0cf0604c7f72d62))
* upgrade dependencies for week 33. Auto-generated by devCalc ([#1713](https://github.com/equinor/ecalc/issues/1713)) ([65db5e0](https://github.com/equinor/ecalc/commit/65db5e0feb5595f74f92dcb10fc7bea748ea2e24))

## [13.11.0](https://github.com/equinor/ecalc/compare/v13.10.0...v13.11.0) (2026-08-12)


### Features

* extract expressions functionality ([45df459](https://github.com/equinor/ecalc/commit/45df4592aa0d17f5e51c114306da2396115a196b))


### Bug Fixes

* **libecalc:** catch InsufficientInletPressureError in finders ([#1712](https://github.com/equinor/ecalc/issues/1712)) ([0733f54](https://github.com/equinor/ecalc/commit/0733f5427c2b08efc73dbd4c65ab6d68da204b4b))
* **libecalc:** improve validation of pressures set to zero ([#1705](https://github.com/equinor/ecalc/issues/1705)) ([5df4878](https://github.com/equinor/ecalc/commit/5df48783ec095a4d679e2265248906fba7b356ff))


### Miscellaneous Chores

* **deps:** bump mermaid ([#1709](https://github.com/equinor/ecalc/issues/1709)) ([e9169bf](https://github.com/equinor/ecalc/commit/e9169bfa3de733633fec05ea2d8fa900c2561dc1))
* **deps:** bump the npm_and_yarn group across 1 directory with 2 updates ([#1711](https://github.com/equinor/ecalc/issues/1711)) ([0fe2d55](https://github.com/equinor/ecalc/commit/0fe2d55145168a69714e1ae771663182a5db0223))
* **deps:** bump zizmorcore/zizmor-action from 0.6.1 to 0.6.2 ([#1710](https://github.com/equinor/ecalc/issues/1710)) ([a426a2d](https://github.com/equinor/ecalc/commit/a426a2d482d54d4c1e6fa81f29643a1bb27431ae))
* only run hooks on pre-commit unless specified ([#1707](https://github.com/equinor/ecalc/issues/1707)) ([ed6423d](https://github.com/equinor/ecalc/commit/ed6423df2cb60874b2b13fd32cc0dec47d065c38))

## [13.10.0](https://github.com/equinor/ecalc/compare/v13.9.0...v13.10.0) (2026-08-06)


### Features

* **libecalc:** add closed-form liquid pump process simulation ([#1681](https://github.com/equinor/ecalc/issues/1681)) ([1b37ab0](https://github.com/equinor/ecalc/commit/1b37ab0851b1c4d6a5b62cf8152ec458da40d705))


### Miscellaneous Chores

* **deps:** bump actions/checkout from 6.0.3 to 7.0.1 ([8489a3c](https://github.com/equinor/ecalc/commit/8489a3c6438a1a8308170a78106ba6131e598adc))
* **deps:** bump astral-sh/setup-uv from 8.3.2 to 9.0.0 ([1f2dd14](https://github.com/equinor/ecalc/commit/1f2dd1488b77089120d0bcf01550a53d7968de88))
* **deps:** bump pypa/gh-action-pypi-publish from 1.14.0 to 1.14.2 ([d7ecdb7](https://github.com/equinor/ecalc/commit/d7ecdb7ddd88ae8f7b597c8e1027f7b99222ca1c))
* **deps:** bump zizmorcore/zizmor-action from 0.6.0 to 0.6.1 ([8cde868](https://github.com/equinor/ecalc/commit/8cde868ba32bb21f9dc54d4f9ac799c17f762b0d))
* handle ecalc and process events ([#1688](https://github.com/equinor/ecalc/issues/1688)) ([69c7d10](https://github.com/equinor/ecalc/commit/69c7d1040d2a35f87541a30e5a368fcf8f1353c2))
* make ecalc compatible with numpy &gt;= 2.4 ([#1686](https://github.com/equinor/ecalc/issues/1686)) ([834a89c](https://github.com/equinor/ecalc/commit/834a89ca54375cfefbfc064b051a0748404dcb56))
* rebundle a compressor ([#1679](https://github.com/equinor/ecalc/issues/1679)) ([d91dd6b](https://github.com/equinor/ecalc/commit/d91dd6b711e2f7e982c021d4682e08e9cf993f98))
* update deps ([#1692](https://github.com/equinor/ecalc/issues/1692)) ([7277272](https://github.com/equinor/ecalc/commit/7277272c497989d41df290e648f7c94de624e33c))
* upgrade dependencies for week 32. Auto-generated by devCalc ([d3561ec](https://github.com/equinor/ecalc/commit/d3561ec5d1ee0248ff0ed849b32ca501a492601d))

## [13.9.0](https://github.com/equinor/ecalc/compare/v13.8.2...v13.9.0) (2026-07-22)


### Features

* **libecalc:** add closed-form pump model for liquids ([#1670](https://github.com/equinor/ecalc/issues/1670)) ([d7b5527](https://github.com/equinor/ecalc/commit/d7b55273ea0a620ed7a80cc8771f552056139147))


### Miscellaneous Chores

* bump numpy to 2.5 ([#1680](https://github.com/equinor/ecalc/issues/1680)) ([4478834](https://github.com/equinor/ecalc/commit/4478834ca872e1ef5ad742099fbe239944b61c1c)), closes [#1664](https://github.com/equinor/ecalc/issues/1664)
* get operational points for a stream through a compressor ([#1676](https://github.com/equinor/ecalc/issues/1676)) ([85c695c](https://github.com/equinor/ecalc/commit/85c695c9f08c0a8bc6c415746c03a13c30e8a2f9))
* pinpoint outlet pressure target failures to connection ([#1675](https://github.com/equinor/ecalc/issues/1675)) ([b6e06ce](https://github.com/equinor/ecalc/commit/b6e06ce811126e08de09746c71ea0f0706798cc9))
* put target constraint on correct unit and connection ([2d0b33b](https://github.com/equinor/ecalc/commit/2d0b33b8c1edbb738859b1a77505f3ddfd4a748c))
* store process section info on ProcessProblem ([#1665](https://github.com/equinor/ecalc/issues/1665)) ([1ef0f0b](https://github.com/equinor/ecalc/commit/1ef0f0b5f39f2a93ce3f987c6abb070bdfbd71b2))
* update github actions week 30 ([#1684](https://github.com/equinor/ecalc/issues/1684)) ([11d7b00](https://github.com/equinor/ecalc/commit/11d7b00f9e5b3caa74f44daf7dae4bf734a4c6b2))
* upgrade dependencies for week 29. Auto-generated by devCalc ([#1673](https://github.com/equinor/ecalc/issues/1673)) ([0669230](https://github.com/equinor/ecalc/commit/0669230175a6abca786ebc4e6c8555653dab0519))
* upgrade dependencies for week 30. Auto-generated by devCalc ([#1683](https://github.com/equinor/ecalc/issues/1683)) ([7f9acaf](https://github.com/equinor/ecalc/commit/7f9acaf0b627aee313aaa8f3f226db95b11c4fcb))
* use pipeline sections instead of pipelines for solvers ([#1668](https://github.com/equinor/ecalc/issues/1668)) ([acb35da](https://github.com/equinor/ecalc/commit/acb35da3e4b609654e567ecbe1176ab1c63af77f))


### Code Refactoring

* cleanup pipeline entities ([#1669](https://github.com/equinor/ecalc/issues/1669)) ([bf2d7fd](https://github.com/equinor/ecalc/commit/bf2d7fdd44a401577a6c29c1667ef8228124e802))
* more fine-grained process errors ([#1650](https://github.com/equinor/ecalc/issues/1650)) ([ce37bec](https://github.com/equinor/ecalc/commit/ce37becf9e98ef9bcabe2270c15cffcc0a927fe0))


### Continuous Integration

* fix invalid workflow ([#1685](https://github.com/equinor/ecalc/issues/1685)) ([297810e](https://github.com/equinor/ecalc/commit/297810ecac9192ad593e440713a5701e6920c2d1))

## [13.8.2](https://github.com/equinor/ecalc/compare/v13.8.1...v13.8.2) (2026-07-01)


### Bug Fixes

* delegate common-ASV pressure control to RecirculationLoopRateFinder ([#1659](https://github.com/equinor/ecalc/issues/1659)) ([5ad6d9b](https://github.com/equinor/ecalc/commit/5ad6d9bdc0533eb4b441975e3af67f5a50152ce3))


### Miscellaneous Chores

* require temperature and pressure in inlet stream ([8e73db1](https://github.com/equinor/ecalc/commit/8e73db1d6849a63d1387876f4a6ef03c4f67b0ac))
* solution failure if asv is triggered when no asv chosen ([#1661](https://github.com/equinor/ecalc/issues/1661)) ([7ea59eb](https://github.com/equinor/ecalc/commit/7ea59eb167dadad7c3189a3a902c3af3df8813a4))
* upgrade dependencies for week 26. Auto-generated by devCalc ([#1658](https://github.com/equinor/ecalc/issues/1658)) ([d9b7f3e](https://github.com/equinor/ecalc/commit/d9b7f3edf096bc85c5f7ea411ffbba949ab58103))
* upgrade dependencies for week 27. Auto-generated by devCalc ([#1663](https://github.com/equinor/ecalc/issues/1663)) ([d64876a](https://github.com/equinor/ecalc/commit/d64876a6cdc7ebe8df8aee0fa9f2bc4730ce45e7))


### Code Refactoring

* per-constraint pressure control and pipeline sectioning by constraint ([#1636](https://github.com/equinor/ecalc/issues/1636)) ([dfb9090](https://github.com/equinor/ecalc/commit/dfb9090458b52975518f5772b17860fec4ded6e0))


### Tests

* add two-stage compressor solver-path matrix tests ([#1640](https://github.com/equinor/ecalc/issues/1640)) ([c032109](https://github.com/equinor/ecalc/commit/c0321095a5cefa83a627a78466477085fdd51ced))


### Continuous Integration

* zizmor action ([#1655](https://github.com/equinor/ecalc/issues/1655)) ([e30777a](https://github.com/equinor/ecalc/commit/e30777a17e38343bab0b1fba03272d28be9a9966))

## [13.8.1](https://github.com/equinor/ecalc/compare/v13.8.0...v13.8.1) (2026-06-22)


### Bug Fixes

* bisection rel_diff not updated on rejected probes ([#1632](https://github.com/equinor/ecalc/issues/1632)) ([e24470e](https://github.com/equinor/ecalc/commit/e24470e5b590c9a834fdae946a3de9bf4b2dbb4d))
* deprecation warning parameterize python ([#1644](https://github.com/equinor/ecalc/issues/1644)) ([0691745](https://github.com/equinor/ecalc/commit/0691745d80334ea0c3087dbea89f32f1e7123ee5))
* **libecalc:** handle EOS failures in ShaftSpeedFinder speed boundary ([#1641](https://github.com/equinor/ecalc/issues/1641)) ([86ad3e9](https://github.com/equinor/ecalc/commit/86ad3e9ddcc869c982096877931da0afc48f4485))
* **libecalc:** return EosFailure when EOS fails at all speeds ([86ad3e9](https://github.com/equinor/ecalc/commit/86ad3e9ddcc869c982096877931da0afc48f4485))
* remove dead stonewall check from IndividualASVAntiSurgeStrategy ([#1649](https://github.com/equinor/ecalc/issues/1649)) ([42aeac5](https://github.com/equinor/ecalc/commit/42aeac58398d99cd32a3eedf928be4176bab0c3f))
* replace common.find_root with RootFindingStrategy in IndividualASVRateControlStrategy ([#1646](https://github.com/equinor/ecalc/issues/1646)) ([938dbbe](https://github.com/equinor/ecalc/commit/938dbbeaf200d4f868ca32f3035b70dc34e1eb3e))


### Miscellaneous Chores

* add inlet and outlet nodes to find start and end of pipeline ([#1648](https://github.com/equinor/ecalc/issues/1648)) ([9401a85](https://github.com/equinor/ecalc/commit/9401a852325a758464bf3a6bb540e788ed04d8f0))
* make choke config handler access its choke setting ([#1635](https://github.com/equinor/ecalc/issues/1635)) ([cdc2ffa](https://github.com/equinor/ecalc/commit/cdc2ffa3c80eb097c658082524e7000f4f43108a))
* remove unused failure ([b406785](https://github.com/equinor/ecalc/commit/b406785cd8a4a2a5d394432111b823b9d208f07c))
* upgrade dependencies for week 25. Auto-generated by devCalc ([#1633](https://github.com/equinor/ecalc/issues/1633)) ([7132d73](https://github.com/equinor/ecalc/commit/7132d733f8773e09f92cf87a4ad47002e7986bf3))
* upgrade dependencies for week 25. Auto-generated by devCalc ([#1642](https://github.com/equinor/ecalc/issues/1642)) ([e6f1717](https://github.com/equinor/ecalc/commit/e6f1717df8021f3948fb1374d5d9ae921b243b06))
* upgrade dependencies for week 26. Auto-generated by devCalc ([#1653](https://github.com/equinor/ecalc/issues/1653)) ([6a440b9](https://github.com/equinor/ecalc/commit/6a440b9acca9e3f375d5c067bc0c30b965992c2e))


### Code Refactoring

* consolidate bisect classes into single Bisect class ([5203196](https://github.com/equinor/ecalc/commit/5203196959b9259f713531b3d0585b90ef86ebbd))
* introduce BisectStrategy, BisectLowest and BisectHighest ([#1630](https://github.com/equinor/ecalc/issues/1630)) ([5203196](https://github.com/equinor/ecalc/commit/5203196959b9259f713531b3d0585b90ef86ebbd))
* **libecalc:** attach pressure-unreachable failures in ShaftSpeedFinder ([7ddf1db](https://github.com/equinor/ecalc/commit/7ddf1db24fd873726551f40daa3b9765b417d975))
* **libecalc:** derive Solution.success from failure ([#1639](https://github.com/equinor/ecalc/issues/1639)) ([d12a0a2](https://github.com/equinor/ecalc/commit/d12a0a25241e99fe5f696b566496e2c4162d48f2))
* **libecalc:** rename single-variable solvers to finders ([#1627](https://github.com/equinor/ecalc/issues/1627)) ([7ddf1db](https://github.com/equinor/ecalc/commit/7ddf1db24fd873726551f40daa3b9765b417d975))
* remove anti-surge config from PipelineSectionSolver ([#1645](https://github.com/equinor/ecalc/issues/1645)) ([c278fbe](https://github.com/equinor/ecalc/commit/c278fbe28f6695758a17cfab955775f728719097))

## [13.8.0](https://github.com/equinor/ecalc/compare/v13.7.9...v13.8.0) (2026-06-12)


### Features

* introduce yaml mixer ([#1619](https://github.com/equinor/ecalc/issues/1619)) ([73bd18e](https://github.com/equinor/ecalc/commit/73bd18e652015f4a0f0f01b64d80ddc9491b0c59))
* introduce yaml splitter ([#1624](https://github.com/equinor/ecalc/issues/1624)) ([f05939f](https://github.com/equinor/ecalc/commit/f05939f802aca74e9bc32f8cca345e0d1b4c575b))
* isenthalpic stream mixing ([#1622](https://github.com/equinor/ecalc/issues/1622)) ([ac7c230](https://github.com/equinor/ecalc/commit/ac7c230d0cbf5fc174d419d22511e03a5923337f))


### Bug Fixes

* assert in consumer-system ([aa94041](https://github.com/equinor/ecalc/commit/aa94041dd0f888c0742ff957ad5b8ef0f6ee40f4))
* **libecalc:** individual_asv_pressure now returns fixed shaft speed instead of nan ([#1618](https://github.com/equinor/ecalc/issues/1618)) ([c2b95cf](https://github.com/equinor/ecalc/commit/c2b95cf0681aaedc612a11e75a2735d73062c8df))
* make sure fuel is defined for the full period of consumer/genset ([a6ac692](https://github.com/equinor/ecalc/commit/a6ac692c0e53c861f885b4879561b49ddab9ea4b))
* make sure FuelModel extrapolates to global time-vector ([f843ece](https://github.com/equinor/ecalc/commit/f843ece0a7a458b9ac552c0f4d52d21f660fc7d2))


### Miscellaneous Chores

* bump NeqSim to 3.13.0 ([#1617](https://github.com/equinor/ecalc/issues/1617)) ([6ae2cd2](https://github.com/equinor/ecalc/commit/6ae2cd207095853284cb70bcf86bf596c6033fc0))
* **deps:** bump actions/checkout from 6.0.2 to 6.0.3 ([#1611](https://github.com/equinor/ecalc/issues/1611)) ([8384df1](https://github.com/equinor/ecalc/commit/8384df1ae9dba1ed8fbe5fe1a333c8bf859619d4))
* **libecalc:** stop importing configuration types via solver files ([#1626](https://github.com/equinor/ecalc/issues/1626)) ([901e95a](https://github.com/equinor/ecalc/commit/901e95a51750deb49dc8ebd68ffd987b2981653f))
* upgrade dependencies for week 24. Auto-generated by devCalc ([8e46bcd](https://github.com/equinor/ecalc/commit/8e46bcd15ade4b7f49cb340aeaba8e581fde1800))
* upgrade dependencies for week 24. Auto-generated by devCalc ([#1616](https://github.com/equinor/ecalc/issues/1616)) ([cb73ef3](https://github.com/equinor/ecalc/commit/cb73ef37171d02fafebf91c73be39d3c1aaff806))


### Code Refactoring

* **libecalc:** extract PipelineSection and rename solver ([#1614](https://github.com/equinor/ecalc/issues/1614)) ([9af700f](https://github.com/equinor/ecalc/commit/9af700f01a469f21d3d1ac2315466c633ecab53a))
* **libecalc:** implement reset_configuration_handler() on individual config handlers ([#1612](https://github.com/equinor/ecalc/issues/1612)) ([b8f73f7](https://github.com/equinor/ecalc/commit/b8f73f73c794a8f2d51e81257badb92239549a73))


### Tests

* add tests for process simulation mapper using yaml builders ([#1608](https://github.com/equinor/ecalc/issues/1608)) ([b590f81](https://github.com/equinor/ecalc/commit/b590f81b848015b794259d7088077523f8ffa301))
* **libecalc:** add single-stage solver-path matrix with golden snapshot baseline ([#1620](https://github.com/equinor/ecalc/issues/1620)) ([e0a6db9](https://github.com/equinor/ecalc/commit/e0a6db98ab447b6313fc496c84baf90a871dfc0b))

## [13.7.9](https://github.com/equinor/ecalc/compare/v13.7.8...v13.7.9) (2026-06-05)


### Bug Fixes

* **libecalc:** compute INDIVIDUAL_ASV_RATE per-stage boundary against realistic upstream inlet ([#1597](https://github.com/equinor/ecalc/issues/1597)) ([4425d9a](https://github.com/equinor/ecalc/commit/4425d9a15cc4cf4281751380388a1dacb808a0ff))
* **libecalc:** reset recirculation inside AntiSurgeStrategy.apply() ([#1594](https://github.com/equinor/ecalc/issues/1594)) ([b9587d2](https://github.com/equinor/ecalc/commit/b9587d2eccdd84641dbcad0c1166c2ce0290674c))
* **libecalc:** surface stonewall failure from upstream-choke pressure control ([#1599](https://github.com/equinor/ecalc/issues/1599)) ([1bad9b7](https://github.com/equinor/ecalc/commit/1bad9b71de074a9eecd891404c0f982d4c4a8f8e))
* **libecalc:** tighten Solution.combine semantics and clean up OutletPressureSolver ([#1609](https://github.com/equinor/ecalc/issues/1609)) ([1e88d67](https://github.com/equinor/ecalc/commit/1e88d671a88c29b37c9e5bf59467039ab5e0eec3))
* **libecalc:** use speed-aware stonewall bounds in common-ASV evaluation ([#1605](https://github.com/equinor/ecalc/issues/1605)) ([194a505](https://github.com/equinor/ecalc/commit/194a505e5b27a4989f69694b5b35ad7447dfe2ca))
* **process:** binary search returns last accepted value instead of arbitrary midpoint ([#1589](https://github.com/equinor/ecalc/issues/1589)) ([3a0ddb0](https://github.com/equinor/ecalc/commit/3a0ddb09bc7762e6392f9a3023e8127c5858f118))


### Miscellaneous Chores

* add process simulation yaml builder ([#1603](https://github.com/equinor/ecalc/issues/1603)) ([e0e6544](https://github.com/equinor/ecalc/commit/e0e6544242cececee4fdfe390f6c673a7a9fdd06))
* add process unit yaml builders ([#1600](https://github.com/equinor/ecalc/issues/1600)) ([0c0f3ba](https://github.com/equinor/ecalc/commit/0c0f3ba1818fab1afb4d6971148617f038c59bef))
* add yaml builders for inlet streams and predefined fluid models ([#1601](https://github.com/equinor/ecalc/issues/1601)) ([c25c15a](https://github.com/equinor/ecalc/commit/c25c15a74c1b52ef312a711ebb9fb805a06bcd58))
* bug in yaml mapper assumed process_units had name attribute ([#1598](https://github.com/equinor/ecalc/issues/1598)) ([d733f96](https://github.com/equinor/ecalc/commit/d733f96f3a207d870a006ddb12c4a32c0ec35c00))
* skip blowing up exception when it is expected ([#1595](https://github.com/equinor/ecalc/issues/1595)) ([4cd7c0d](https://github.com/equinor/ecalc/commit/4cd7c0dd28beb6aad0e678592d0e272e08be2675))
* upgrade dependencies for week 23. Auto-generated by devCalc ([#1606](https://github.com/equinor/ecalc/issues/1606)) ([7f19646](https://github.com/equinor/ecalc/commit/7f19646bdd1a671b047975f5545f0f220a18b85d))


### Code Refactoring

* extract production solver assembly from test-only builder ([#1596](https://github.com/equinor/ecalc/issues/1596)) ([b2df1db](https://github.com/equinor/ecalc/commit/b2df1db57b3e2a4d002d6fc6a1273c73046959f8))
* **libecalc:** lift inline recirculation resets into PressureControlStrategy.reset() ([b9587d2](https://github.com/equinor/ecalc/commit/b9587d2eccdd84641dbcad0c1166c2ce0290674c))
* replace yaml compressor stages with process units in pipeline ([#1591](https://github.com/equinor/ecalc/issues/1591)) ([9f47f9e](https://github.com/equinor/ecalc/commit/9f47f9e067d94dd1f27967a14b6ec08b04ab0613))


### Tests

* use fixture factories instead of functions directly ([46f5f75](https://github.com/equinor/ecalc/commit/46f5f7521191ad5d9bdb2baf5c9606bdeb26436e))

## [13.7.8](https://github.com/equinor/ecalc/compare/v13.7.7...v13.7.8) (2026-05-28)


### Bug Fixes

* **process:** short-circuit RateTooHigh before anti-surge in OutletPressureSolver ([#1588](https://github.com/equinor/ecalc/issues/1588)) ([78bd2de](https://github.com/equinor/ecalc/commit/78bd2deac4bc4ec3cddaa0b7efa55864640e641c))
* recompute anti-surge recirculation at each upstream-choke probe ([#1583](https://github.com/equinor/ecalc/issues/1583)) ([204bf4b](https://github.com/equinor/ecalc/commit/204bf4bdc3244d1ec7f1423e14c60b4cb6447f53))


### Miscellaneous Chores

* predefined configurations ([#1586](https://github.com/equinor/ecalc/issues/1586)) ([cf1e886](https://github.com/equinor/ecalc/commit/cf1e88649fed1d140f577a54a28253e11306001a))


### Code Refactoring

* introduce YamlProcessUnit types and rename to YamlProcessPipeline ([#1581](https://github.com/equinor/ecalc/issues/1581)) ([7b46cb9](https://github.com/equinor/ecalc/commit/7b46cb9f9000d9d6978e9b9d0107da6a2404c90d))
* move new YAML process model into yaml_types/process/ ([#1587](https://github.com/equinor/ecalc/issues/1587)) ([d8a40b4](https://github.com/equinor/ecalc/commit/d8a40b45425e95bd70b1e6ac8fad91e72c2c686e))
* **solver:** extract rate-recovery helpers ([#1577](https://github.com/equinor/ecalc/issues/1577)) ([43a477a](https://github.com/equinor/ecalc/commit/43a477a652a5a828052a1c07c9d092b75b363c7a))

## [13.7.7](https://github.com/equinor/ecalc/compare/v13.7.6...v13.7.7) (2026-05-27)


### Miscellaneous Chores

* upgrade dependencies for week 22. Auto-generated by devCalc ([#1584](https://github.com/equinor/ecalc/issues/1584)) ([fb7c987](https://github.com/equinor/ecalc/commit/fb7c98796db9dfa031bf213005e670a640fd1459))
* use list of periods instead of cumbersome periods class ([#1573](https://github.com/equinor/ecalc/issues/1573)) ([e3cfdd7](https://github.com/equinor/ecalc/commit/e3cfdd777634d877c5d3003f0d5c4e585f53062a))


### Code Refactoring

* **solver:** typed Solution failures and factories ([#1575](https://github.com/equinor/ecalc/issues/1575)) ([30a60b2](https://github.com/equinor/ecalc/commit/30a60b24967c50ec3e2e4712c599402b9c9cf12c))


### Tests

* add compressor solver-path matrix regression tests ([#1582](https://github.com/equinor/ecalc/issues/1582)) ([41469c9](https://github.com/equinor/ecalc/commit/41469c9beb96675a03323f8dcf990d7038857bab))

## [13.7.6](https://github.com/equinor/ecalc/compare/v13.7.5...v13.7.6) (2026-05-21)


### Miscellaneous Chores

* run release please on push ([0b551df](https://github.com/equinor/ecalc/commit/0b551df71c72e884069554b4f222b4911587881e))
* upgrade dependencies for week 21. Auto-generated by devCalc ([#1569](https://github.com/equinor/ecalc/issues/1569)) ([215d605](https://github.com/equinor/ecalc/commit/215d605e3bd3cb6e2278e81da3d4999799e87042))
* work with process unit configurations ([#1571](https://github.com/equinor/ecalc/issues/1571)) ([27db2da](https://github.com/equinor/ecalc/commit/27db2da2e0dd435dc4196413af95fb118b13e47a))

## [13.7.5](https://github.com/equinor/ecalc/compare/v13.7.4...v13.7.5) (2026-05-20)


### Miscellaneous Chores

* add names to process simulation, process pipeline ([d44d7f8](https://github.com/equinor/ecalc/commit/d44d7f89641504a52fefb60f7c238684c47cdf3b))

## [13.7.4](https://github.com/equinor/ecalc/compare/v13.7.3...v13.7.4) (2026-05-19)


### Miscellaneous Chores

* expose properties explicitly ([#1564](https://github.com/equinor/ecalc/issues/1564)) ([aadaa12](https://github.com/equinor/ecalc/commit/aadaa128987bf42fea78bbe6ae259fcde9c3dd24))

## [13.7.3](https://github.com/equinor/ecalc/compare/v13.7.2...v13.7.3) (2026-05-19)


### Miscellaneous Chores

* add compressors parameter to shaft ([cfb7915](https://github.com/equinor/ecalc/commit/cfb7915924669964071a273dae413652346f9684))
* improve resource discovery and reference handling for new sections ([#1557](https://github.com/equinor/ecalc/issues/1557)) ([77e5d7e](https://github.com/equinor/ecalc/commit/77e5d7e59ee061a27e7010c38a29bec05ee40073))
* upgrade dependencies for week 21. Auto-generated by devCalc ([#1558](https://github.com/equinor/ecalc/issues/1558)) ([77c40ab](https://github.com/equinor/ecalc/commit/77c40ab49f67bfe600d7e70502e06a8dc0871e01))


### Code Refactoring

* consolidate conditions ([#1561](https://github.com/equinor/ecalc/issues/1561)) ([f77d917](https://github.com/equinor/ecalc/commit/f77d9179329c789d591fc3579d468ccdf9313937))

## [13.7.2](https://github.com/equinor/ecalc/compare/v13.7.1...v13.7.2) (2026-05-18)


### Bug Fixes

* **neqsim:** re-flash gas-only system after liquid removal ([#1553](https://github.com/equinor/ecalc/issues/1553)) ([f5639d7](https://github.com/equinor/ecalc/commit/f5639d793e6396e6d79144f9d59d9aff9c8dcaff))
* **process:** raise on non-positive inlet molar mass in LiquidRemover ([1a745f3](https://github.com/equinor/ecalc/commit/1a745f3bb490d69e5330ad6429d3c471f193dbae))
* **process:** scale mass rate when LiquidRemover drops out liquid phase ([#1546](https://github.com/equinor/ecalc/issues/1546)) ([1a745f3](https://github.com/equinor/ecalc/commit/1a745f3bb490d69e5330ad6429d3c471f193dbae))
* return zero rates instead of NaN for zero-rate compressor timesteps ([#1535](https://github.com/equinor/ecalc/issues/1535)) ([faa2f4e](https://github.com/equinor/ecalc/commit/faa2f4e913cdb4ac7f0bd31e7b41bf979cf0a915))


### Documentation

* changelog entry for LiquidRemover mass-rate fix ([1a745f3](https://github.com/equinor/ecalc/commit/1a745f3bb490d69e5330ad6429d3c471f193dbae))
* changelog entry for zero-rate NaN fix ([faa2f4e](https://github.com/equinor/ecalc/commit/faa2f4e913cdb4ac7f0bd31e7b41bf979cf0a915))


### Miscellaneous Chores

* add process timesteps to simulation ([#1556](https://github.com/equinor/ecalc/issues/1556)) ([5db8cea](https://github.com/equinor/ecalc/commit/5db8cea39fb6daef1f85049919349af7f3cbb0c5))
* expose configuration handlers ([a938235](https://github.com/equinor/ecalc/commit/a938235d4a163e523dec66121fafc0bdb1e18484))
* upgrade dependencies for week 20. Auto-generated by devCalc ([f71f21c](https://github.com/equinor/ecalc/commit/f71f21cbfb3206fb3e7c25f8e23cba237804adc1))


### Tests

* **process:** assert LiquidRemover raises on non-positive inlet molar mass ([1a745f3](https://github.com/equinor/ecalc/commit/1a745f3bb490d69e5330ad6429d3c471f193dbae))
* **process:** assert LiquidRemover scales mass rate by gas mass fraction ([1a745f3](https://github.com/equinor/ecalc/commit/1a745f3bb490d69e5330ad6429d3c471f193dbae))

## [13.7.1](https://github.com/equinor/ecalc/compare/v13.7.0...v13.7.1) (2026-05-08)


### Bug Fixes

* harden compressor PH flash robustness and error handling ([#1540](https://github.com/equinor/ecalc/issues/1540)) ([684e94b](https://github.com/equinor/ecalc/commit/684e94bcd2c4b00c9aa098d2fa0120d5a0dc9db6))


### Miscellaneous Chores

* add basedpyright to prek ([7d9b8e4](https://github.com/equinor/ecalc/commit/7d9b8e4982b1e5144b9fb261595f36f64b4fcb21))
* change to use value object dataclass transform decorator ([#1536](https://github.com/equinor/ecalc/issues/1536)) ([74d251c](https://github.com/equinor/ecalc/commit/74d251ccf622da2ccb09027794bdbcba77122a1b))
* core team owner of baseline ([fdd5b9c](https://github.com/equinor/ecalc/commit/fdd5b9cf28a09a4859283a4be7ed41dacd88cff5))
* upgrade dependencies for week 19. Auto-generated by devCalc ([#1538](https://github.com/equinor/ecalc/issues/1538)) ([9d0bbef](https://github.com/equinor/ecalc/commit/9d0bbef3171facc8fbff8c8e7a8f6e6f8fd1946f))
* use prek ([d02d329](https://github.com/equinor/ecalc/commit/d02d32998421ca1b498a5fb0d48cbcdb8d7fc139))


### Tests

* add test to deny import of pydantic in domain ([#1541](https://github.com/equinor/ecalc/issues/1541)) ([37d802d](https://github.com/equinor/ecalc/commit/37d802df2d0c9faa2e835c4be61422a4e91810c7))
* architectural fitness tests ([#1533](https://github.com/equinor/ecalc/issues/1533)) ([ea8ee8a](https://github.com/equinor/ecalc/commit/ea8ee8a6205594ba41e09ca7ea2142d1dbb4184b))

## [13.7.0](https://github.com/equinor/ecalc/compare/v13.6.0...v13.7.0) (2026-05-04)


### Features

* MultiShaftEqualRatioSolver — equal-ratio independently-shafted train ([91fc2e7](https://github.com/equinor/ecalc/commit/91fc2e79323a7668da7f6e6d6103133e4a17fc12))
* MultiShaftSolver — sequential solver with caller-supplied pressure targets ([#1527](https://github.com/equinor/ecalc/issues/1527)) ([91fc2e7](https://github.com/equinor/ecalc/commit/91fc2e79323a7668da7f6e6d6103133e4a17fc12))


### Bug Fixes

* guard against zero pressure in get_max_standard_rate ([#1532](https://github.com/equinor/ecalc/issues/1532)) ([ce1723e](https://github.com/equinor/ecalc/commit/ce1723e6bd908777340640b81a82ddbe36dba845))
* short-circuit multi pressure solver on per-segment failure ([f72a717](https://github.com/equinor/ecalc/commit/f72a7170b173d5c1b7e5f6495e88db221571f27d))
* upstream choke solver returns false success at rate capacity boundary ([#1529](https://github.com/equinor/ecalc/issues/1529)) ([64ce9ae](https://github.com/equinor/ecalc/commit/64ce9ae7ae787e2575883a0af267d96b00a9bf46))


### Miscellaneous Chores

* move time series stream and time aware process objects ([#1531](https://github.com/equinor/ecalc/issues/1531)) ([a2a9e16](https://github.com/equinor/ecalc/commit/a2a9e1600dacfea3a87e84f13892d41301385c17))
* proposal to also have a decorator for value objects ([#1517](https://github.com/equinor/ecalc/issues/1517)) ([bcaf0be](https://github.com/equinor/ecalc/commit/bcaf0bee1c80c2c3766ba9edce947b5fcae0763b))


### Code Refactoring

* clean upstream choke solver — remove try/except surrogate, add precondition assert ([64ce9ae](https://github.com/equinor/ecalc/commit/64ce9ae7ae787e2575883a0af267d96b00a9bf46))


### Tests

* cover max-choke-above-target path in upstream choke solver ([64ce9ae](https://github.com/equinor/ecalc/commit/64ce9ae7ae787e2575883a0af267d96b00a9bf46))
* failing first segment in multi pressure solver ([#1528](https://github.com/equinor/ecalc/issues/1528)) ([f72a717](https://github.com/equinor/ecalc/commit/f72a7170b173d5c1b7e5f6495e88db221571f27d))

## [13.6.0](https://github.com/equinor/ecalc/compare/v13.5.1...v13.6.0) (2026-05-01)


### Features

* add flare stp column ([#1509](https://github.com/equinor/ecalc/issues/1509)) ([2b919fb](https://github.com/equinor/ecalc/commit/2b919fbff409c6d71c5b40963067c1338ca1125d))


### Bug Fixes

* replace stonewall-lookup with binary search in FeasibilitySolver ([#1513](https://github.com/equinor/ecalc/issues/1513)) ([66726c1](https://github.com/equinor/ecalc/commit/66726c1d67071891027f440ec8c43c101c80bb5a))
* reset recirculation before computing pressure control boundary ([#1515](https://github.com/equinor/ecalc/issues/1515)) ([90bd9ab](https://github.com/equinor/ecalc/commit/90bd9ab636e0e075740bbc2d9768b4bf38c08a14))


### Miscellaneous Chores

* bump pytest version ([#1521](https://github.com/equinor/ecalc/issues/1521)) ([f62ccc4](https://github.com/equinor/ecalc/commit/f62ccc4087ff9bdb371cd17fe0b1a1e59eba7a50))
* clean up some process imports ([3a357de](https://github.com/equinor/ecalc/commit/3a357de61baea8863425081eb51f43da5f09497d))
* **deps:** bump actions/setup-node from 6.3.0 to 6.4.0 ([#1495](https://github.com/equinor/ecalc/issues/1495)) ([713943d](https://github.com/equinor/ecalc/commit/713943d3b17a2aff0803a5adf17199f0c6a0ad46))
* **deps:** bump actions/upload-artifact from 7.0.0 to 7.0.1 ([#1479](https://github.com/equinor/ecalc/issues/1479)) ([c67e530](https://github.com/equinor/ecalc/commit/c67e530c4435ff85219dcad078cb91f6820f1810))
* **deps:** bump astral-sh/setup-uv from 8.0.0 to 8.1.0 ([#1493](https://github.com/equinor/ecalc/issues/1493)) ([e5abab8](https://github.com/equinor/ecalc/commit/e5abab8fce0092fc8d95a584e1fe6bb4bf3cd44b))
* **deps:** bump googleapis/release-please-action from 4.4.0 to 5.0.0 ([#1507](https://github.com/equinor/ecalc/issues/1507)) ([6b97f3f](https://github.com/equinor/ecalc/commit/6b97f3fed0cb477d6e823cfc198775c33a6f72c5))
* fix formatting ([#1514](https://github.com/equinor/ecalc/issues/1514)) ([8ebfe4b](https://github.com/equinor/ecalc/commit/8ebfe4b696d2a723b70d9780cc66952fc403eed3))
* move and rename domain validation exception ([#1526](https://github.com/equinor/ecalc/issues/1526)) ([2586638](https://github.com/equinor/ecalc/commit/2586638c1d2ecc50e267470e36662d7f78562d7d))
* move process tests ([3b99163](https://github.com/equinor/ecalc/commit/3b9916362f28e9bcb91a8490eb6494548c998c3b))
* move process to libecalc.process ([fe59e09](https://github.com/equinor/ecalc/commit/fe59e095668b5e8118aea79a83d7664d4d484b87))
* remove outdated log warnings ([#1434](https://github.com/equinor/ecalc/issues/1434)) ([18b9be2](https://github.com/equinor/ecalc/commit/18b9be29753b1ece8e6b3e5fa57ca14ca6491a31))
* upgrade dependencies for week 18. Auto-generated by devCalc ([#1522](https://github.com/equinor/ecalc/issues/1522)) ([8464ac9](https://github.com/equinor/ecalc/commit/8464ac9561144143b376323217e1e31a38c271a0))
* upgrade uv support ([#1520](https://github.com/equinor/ecalc/issues/1520)) ([1514bc8](https://github.com/equinor/ecalc/commit/1514bc85160488808c367f984e2160003df23c72))
* use uuid7 instead of uuid4 for new entities ([#1503](https://github.com/equinor/ecalc/issues/1503)) ([ed5d55e](https://github.com/equinor/ecalc/commit/ed5d55e84a1316c85061cee4bd5bddfc3955fb1a))


### Code Refactoring

* consolidate state reset via ProcessRunner.reset_to ([#1518](https://github.com/equinor/ecalc/issues/1518)) ([879e177](https://github.com/equinor/ecalc/commit/879e1776d738955a63728c5eaddec126aabdef7a))
* individual asv pressure solve each stage on its own outlet ([#1511](https://github.com/equinor/ecalc/issues/1511)) ([6ad8dc2](https://github.com/equinor/ecalc/commit/6ad8dc205997036dc8f2399b3aa0792f098dc1e6))
* update boundary calculations for Common ASV strategies ([#1508](https://github.com/equinor/ecalc/issues/1508)) ([46a3506](https://github.com/equinor/ecalc/commit/46a3506d72fac9094139f5b7b107fd37dfc7ae1e))


### Tests

* FeasibilitySolver excess rate coverage ([66726c1](https://github.com/equinor/ecalc/commit/66726c1d67071891027f440ec8c43c101c80bb5a))


### Continuous Integration

* update pre-commit hooks and py 3.12 syntax ([#1512](https://github.com/equinor/ecalc/issues/1512)) ([d779fd8](https://github.com/equinor/ecalc/commit/d779fd860a41569f8aa85fab9b323de5a766f85d))

## [13.5.1](https://github.com/equinor/ecalc/compare/v13.5.0...v13.5.1) (2026-04-24)


### Miscellaneous Chores

* add stream distribution config ([1bc4937](https://github.com/equinor/ecalc/commit/1bc49376f3c1e307c966a43430e0f7fa28103c9a))
* deal with compressor stage ([a593aa9](https://github.com/equinor/ecalc/commit/a593aa91182234bc79232b602db178f567978cde))
* **neqsim:** bump bundled NeqSim.jar from 3.0.38 to 3.8.0-Java8 ([#1504](https://github.com/equinor/ecalc/issues/1504)) ([45e4f74](https://github.com/equinor/ecalc/commit/45e4f7435e35e4ce23cfd3a78c9d1c913fbb6e13))
* upgrade dependencies for week 17. Auto-generated by devCalc ([#1502](https://github.com/equinor/ecalc/issues/1502)) ([f785560](https://github.com/equinor/ecalc/commit/f7855603c742d350fa8a326836c2296352479d86))

## [13.5.0](https://github.com/equinor/ecalc/compare/v13.4.0...v13.5.0) (2026-04-22)


### Features

* add pandas 3.x compatibility and upgrade ([#1491](https://github.com/equinor/ecalc/issues/1491)) ([f5a3016](https://github.com/equinor/ecalc/commit/f5a3016ffedd35b45246b1439b9bb4c3a6a5079f))


### Documentation

* improve expressions documentation with order of operations ([#1480](https://github.com/equinor/ecalc/issues/1480)) ([a132c19](https://github.com/equinor/ecalc/commit/a132c19c9d93499416773a1c3360bfb5d3b5a34e))


### Miscellaneous Chores

* change range resolving for pandas, rich wrt komodo + dep upd ([#1494](https://github.com/equinor/ecalc/issues/1494)) ([c7922e5](https://github.com/equinor/ecalc/commit/c7922e5d81d177f741e8db5c808341d8048aede7))
* **docs:** update docusaurus ([#1485](https://github.com/equinor/ecalc/issues/1485)) ([6d5fbf7](https://github.com/equinor/ecalc/commit/6d5fbf7fc81e0ffc5a1db2d06697881395005e8a))
* fix temp publish changes ([a91a6dd](https://github.com/equinor/ecalc/commit/a91a6dd281ca2694371487ad28ab523fad67b045))
* mapping from yaml to temporary domain/DTO representation ([#1490](https://github.com/equinor/ecalc/issues/1490)) ([742c773](https://github.com/equinor/ecalc/commit/742c773b581967a0101e3d318a99897bbe0188bb))
* release 13.5.0 ([7f99ec9](https://github.com/equinor/ecalc/commit/7f99ec97ac93e9b066a93e142afa998c0b6ef04c))
* upgrade dependencies for week 16. Auto-generated by devCalc ([#1489](https://github.com/equinor/ecalc/issues/1489)) ([b1ad686](https://github.com/equinor/ecalc/commit/b1ad686508bdd22d89acf72ed6b50c0a7e3a558d))


### Code Refactoring

* drop FluidService from RecirculationLoop, DirectSplitter and DirectMixer ([#1487](https://github.com/equinor/ecalc/issues/1487)) ([8ff99f8](https://github.com/equinor/ecalc/commit/8ff99f8114dd56ab81d3ea521bb2816ff80b12f3))
* invert shaft-compressor relationship ([#1481](https://github.com/equinor/ecalc/issues/1481)) ([7386e54](https://github.com/equinor/ecalc/commit/7386e54406738b81dca8573212da6df906fbad98))
* **process-solver:** use Solution.combine() to merge configurations and track success ([#1460](https://github.com/equinor/ecalc/issues/1460)) ([87b3864](https://github.com/equinor/ecalc/commit/87b386431f231ad3c11543f6e6dbc2ab11f4523f))
* rename simulation unit to configuration handler ([30e0bfe](https://github.com/equinor/ecalc/commit/30e0bfef36852484d813ad2fabe9b22044917c21))
* separate configuration handlers from process units ([4849ed4](https://github.com/equinor/ecalc/commit/4849ed4cb2331427c9350b65ff0faff237f260a4))

## [13.4.0](https://github.com/equinor/ecalc/compare/v13.2.0...v13.4.0) (2026-04-10) {/* #1340-2026-04-10 */}


### Features {/* #features */}

* introduce GasCompressor as a process unit ([#1435](https://github.com/equinor/ecalc/issues/1435)) ([41d12e9](https://github.com/equinor/ecalc/commit/41d12e988453f58515c22f1f83c9900627ad86e1))
* **process_solver:** MultiPressureSolver for N ordered pressure targets on a shared shaft ([#1452](https://github.com/equinor/ecalc/issues/1452)) ([b1141f9](https://github.com/equinor/ecalc/commit/b1141f9fafd67c56dd6dec0a8c6580c7588f015e))
* **solver:** add structured failure events to Solution ([#1458](https://github.com/equinor/ecalc/issues/1458)) ([7167fa3](https://github.com/equinor/ecalc/commit/7167fa3226155752d3ff29949c9e8f1bf347cfec))


### Bug Fixes {/* #bug-fixes */}

* **individual_asv:** stable recirculation boundary and correct success flag ([#1451](https://github.com/equinor/ecalc/issues/1451)) ([9ad1cce](https://github.com/equinor/ecalc/commit/9ad1cce6c3bb5f96f32c0bd9670d5cbfa5274258))
* **outlet-pressure-solver:** return failure when rate is outside chart envelope ([6bf7397](https://github.com/equinor/ecalc/commit/6bf7397443dd7e8fc08385e4239e62459740427f))
* **recirculation-solver:** return failure when rate is above stonewall at zero recirculation ([#1455](https://github.com/equinor/ecalc/issues/1455)) ([6bf7397](https://github.com/equinor/ecalc/commit/6bf7397443dd7e8fc08385e4239e62459740427f))
* upstream choke crashes with RateTooHighError at max choke ([#1446](https://github.com/equinor/ecalc/issues/1446)) ([dec649f](https://github.com/equinor/ecalc/commit/dec649f5ae9ce16b837ddaecea7979e566803065))


### Documentation {/* #documentation */}

* Update changelog for breaking changes in LTP/STP ([#1433](https://github.com/equinor/ecalc/issues/1433)) ([8abcc56](https://github.com/equinor/ecalc/commit/8abcc563e47b9cc5840cb39852061bd089908108))


### Miscellaneous Chores {/* #miscellaneous-chores */}

* clarify default values by specifying Field as Annotated ([15b23ae](https://github.com/equinor/ecalc/commit/15b23ae856a6b5f26cbc8d61de68529b0401ae39))
* common filesystem for uv cache and venv ([97cb8e3](https://github.com/equinor/ecalc/commit/97cb8e3a63b4ef95ee8f67ee17e78d03a912bc1c))
* **deps:** bump actions/download-artifact from 7 to 8 ([500205f](https://github.com/equinor/ecalc/commit/500205fe3c89bca0c8978d212d75e6059ad7643b))
* **deps:** bump astral-sh/setup-uv from 7.6.0 to 8.0.0 ([#1465](https://github.com/equinor/ecalc/issues/1465)) ([359eb46](https://github.com/equinor/ecalc/commit/359eb462d19b039592a8e9f9331fbb94370ada03))
* **deps:** bump pypa/gh-action-pypi-publish from 1.13.0 to 1.14.0 ([b05a6d0](https://github.com/equinor/ecalc/commit/b05a6d05f969ec7b746d9f537354e48b7a8d1c12))
* fix process error typing ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* fix ProcessSystem usage in asv solver ([c95e425](https://github.com/equinor/ecalc/commit/c95e4256c104083b8d3a89f96f64659b4f032d58))
* fix run.py typing error ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* fix speed boundary ([61af842](https://github.com/equinor/ecalc/commit/61af842c699406dc3204e716d8140c7d73f3d61b))
* idea settings ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* improve punctuation and spacing of errors ([#1456](https://github.com/equinor/ecalc/issues/1456)) ([30b2b43](https://github.com/equinor/ecalc/commit/30b2b43a60226b349de931ea93438248933fb868))
* improve readability of asv solver code ([#1407](https://github.com/equinor/ecalc/issues/1407)) ([458b7c7](https://github.com/equinor/ecalc/commit/458b7c7fa9eea706f877489d790a7789670833a1))
* init mapping ([7cb3d87](https://github.com/equinor/ecalc/commit/7cb3d87ad77b7c5feedc2969677c5918070d2e69))
* introduce process simulator ([71ce3af](https://github.com/equinor/ecalc/commit/71ce3afc5f41d94d9c2ba6de1d0884f20a60d8d5))
* introduce process system id ([e662bc1](https://github.com/equinor/ecalc/commit/e662bc11c34cdc5fe1a70862758dc19b206da66e))
* introduce ProcessUnitId ([7093ecc](https://github.com/equinor/ecalc/commit/7093ecc64f679e60824d55b217b4c7109265afd9))
* introduce StreamPropagator ([7aa0a8a](https://github.com/equinor/ecalc/commit/7aa0a8af01713d4a63e4d3ae34b2f337d7e4fccc))
* **main:** release 13.3.0 ([#1409](https://github.com/equinor/ecalc/issues/1409)) ([4054ed5](https://github.com/equinor/ecalc/commit/4054ed53a27f4d853f588ae81cbf463263ff36c3))
* pandas stubs and some cli fixes ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* rename ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* rename ASVSolver to OutletPressureSolver ([4b57ae1](https://github.com/equinor/ecalc/commit/4b57ae1614b176e2fe48759c8bb2f5534a847532))
* rename OutletPressureSolver find_solution method ([1e8269a](https://github.com/equinor/ecalc/commit/1e8269a90e0c4279e8eaf1bf5bc0f636ffce19fb))
* reportMissingTypeStubs ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* requirements.txt no longer needed ([#1468](https://github.com/equinor/ecalc/issues/1468)) ([f80dad1](https://github.com/equinor/ecalc/commit/f80dad1e90bf52334ff4f0367959fc1955b92665))
* typing fixes ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* update ASVSolver instantiation ([7aa62c5](https://github.com/equinor/ecalc/commit/7aa62c54b910fd3607685281f58d830f89b75eca))
* update npmrc cooldown ([#1422](https://github.com/equinor/ecalc/issues/1422)) ([6907ec8](https://github.com/equinor/ecalc/commit/6907ec8328a3d173d7e64a8c674cb87da7991712))
* update readme ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))
* upgrade dependencies for week 11. Auto-generated by devCalc ([cbc2168](https://github.com/equinor/ecalc/commit/cbc21682380255a1e2b0552cf13821c4f36dc23a))
* upgrade dependencies for week 11. Auto-generated by devCalc ([#1416](https://github.com/equinor/ecalc/issues/1416)) ([0b81cc1](https://github.com/equinor/ecalc/commit/0b81cc1058766e4f11cf2f1a47e47bbe37c0e91b))
* upgrade dependencies for week 12. Auto-generated by devCalc ([#1439](https://github.com/equinor/ecalc/issues/1439)) ([66f62cb](https://github.com/equinor/ecalc/commit/66f62cb93f1943b43536e49c66d9fd8ede363bba))
* upgrade dependencies for week 13. Auto-generated by devCalc ([#1461](https://github.com/equinor/ecalc/issues/1461)) ([97a4e55](https://github.com/equinor/ecalc/commit/97a4e55ad6d9190db5dcdbefc3d7c327c3a57e53))
* upgrade dependencies for week 14. Auto-generated by devCalc ([#1463](https://github.com/equinor/ecalc/issues/1463)) ([90a14eb](https://github.com/equinor/ecalc/commit/90a14eb48388b198d3c69249e2bfc292390d74a7))
* upgrade dependencies for week 15. Auto-generated by devCalc ([#1466](https://github.com/equinor/ecalc/issues/1466)) ([b627030](https://github.com/equinor/ecalc/commit/b62703036b12f11304b37cd6d4e42ed6a4b53e57))
* use basedpyright ([90aebf6](https://github.com/equinor/ecalc/commit/90aebf6d10d55c2f4e1e2d41d949447f6beabaca))


### Code Refactoring {/* #code-refactoring */}

* add get_configuration to Solution ([#1459](https://github.com/equinor/ecalc/issues/1459)) ([ec7c355](https://github.com/equinor/ecalc/commit/ec7c355ff24945b895a7973387424bdc23e19e9e))
* extract Configurations and SimulationUnitId from ProcessRunner to break import cycle ([ec7c355](https://github.com/equinor/ecalc/commit/ec7c355ff24945b895a7973387424bdc23e19e9e))
* implement common asv pressure control strategy ([#1413](https://github.com/equinor/ecalc/issues/1413)) ([761f9dc](https://github.com/equinor/ecalc/commit/761f9dc2bb6a9d4e1bdf25cc8eb613229ee60ad4))
* implement individual asv pressure control strategy ([#1414](https://github.com/equinor/ecalc/issues/1414)) ([2c29e85](https://github.com/equinor/ecalc/commit/2c29e8594125f8cac968366cc11f16657ce30d99))
* introduce anti surge strategy ([#1417](https://github.com/equinor/ecalc/issues/1417)) ([711cb0b](https://github.com/equinor/ecalc/commit/711cb0b9b5794168d486fb564d935e14fbd1a493))
* introduce downstream choke pressure control strategy ([#1424](https://github.com/equinor/ecalc/issues/1424)) ([4c404c2](https://github.com/equinor/ecalc/commit/4c404c2928667c4986cc81884c8e528d9aa4050c))
* introduce FeasibilitySolver and StreamDistributionItem ([#1457](https://github.com/equinor/ecalc/issues/1457)) ([6e7b4ea](https://github.com/equinor/ecalc/commit/6e7b4ea8b486c806c360c5a02fff08b1101c0a79))
* introduce individual asv anti surge strategy ([#1418](https://github.com/equinor/ecalc/issues/1418)) ([0d312d5](https://github.com/equinor/ecalc/commit/0d312d5bc189525ee76cb694451eb07266b49eaa))
* introduce OpertaingConfiguration as union of speed-, choke-, and recircconfigurations ([ec7c355](https://github.com/equinor/ecalc/commit/ec7c355ff24945b895a7973387424bdc23e19e9e))
* introduce pressure control strategy interface ([#1410](https://github.com/equinor/ecalc/issues/1410)) ([da31be8](https://github.com/equinor/ecalc/commit/da31be80c62d213fb22869d287f3abbb705ac946))
* introduce upstream choke pressure control strategy ([#1427](https://github.com/equinor/ecalc/issues/1427)) ([898ad6c](https://github.com/equinor/ecalc/commit/898ad6c22c142e0301f421a65c45d29c689ba4a7))
* move recirculation range calculation to `CompressorStageProcessUnit` ([#1415](https://github.com/equinor/ecalc/issues/1415)) ([7a6e276](https://github.com/equinor/ecalc/commit/7a6e27655c9286e174a1fdb1dff4885b32e3208c))
* rename Compressor to LegacyCompressor and GasCompressor to Compressor ([41d12e9](https://github.com/equinor/ecalc/commit/41d12e988453f58515c22f1f83c9900627ad86e1))
* rename Mixer/Splitter to Legacy, introduce single-stream ProcessUnit variants ([#1449](https://github.com/equinor/ecalc/issues/1449)) ([ea02f9a](https://github.com/equinor/ecalc/commit/ea02f9a5cad8abe5221f3b492415bd67a168f2e5))
* use Compressor in process solvers, drop StageProcessUnit ([#1447](https://github.com/equinor/ecalc/issues/1447)) ([bed95cb](https://github.com/equinor/ecalc/commit/bed95cb63b18e2c267d9d62904a4bc5c77b21fd2))


### Tests {/* #tests */}

* add unit tests for Compressor process unit ([41d12e9](https://github.com/equinor/ecalc/commit/41d12e988453f58515c22f1f83c9900627ad86e1))


### Continuous Integration {/* #continuous-integration */}

* non-persistent credentials in github actions ([#1464](https://github.com/equinor/ecalc/issues/1464)) ([aca4b36](https://github.com/equinor/ecalc/commit/aca4b363a6fa3929450c3daa52722d1b801d8e8b))
* pin actions to sha ([#1462](https://github.com/equinor/ecalc/issues/1462)) ([e0fb878](https://github.com/equinor/ecalc/commit/e0fb878f73bf85df37488b96d320aca255f1310a))
* remove false positive vulns from GHAS dependabot ([84dd740](https://github.com/equinor/ecalc/commit/84dd740da3f8164838e539be409df30e70ebf18f))

## [13.2.0](https://github.com/equinor/ecalc/compare/v13.1.1...v13.2.0) (2026-03-05) {/* #1320-2026-03-05 */}


### Features {/* #features-1 */}

* adding support for stp export of new columns ([#1406](https://github.com/equinor/ecalc/issues/1406)) ([5f94a4c](https://github.com/equinor/ecalc/commit/5f94a4c78c896d2e9c396287faeb260afc0a51da))


### Bug Fixes {/* #bug-fixes-1 */}

* make resource header names case-insensitive ([#1405](https://github.com/equinor/ecalc/issues/1405)) ([d4b9127](https://github.com/equinor/ecalc/commit/d4b9127c2bcd86d3b73aa91b5e910e5c54308ccc))


### Miscellaneous Chores {/* #miscellaneous-chores-1 */}

* **deps:** bump actions/upload-artifact from 6 to 7 ([d65fa1f](https://github.com/equinor/ecalc/commit/d65fa1f6f8cfc3f318af3e0776552d23b16e65f4))
* upgrade dependencies for week 10. Auto-generated by devCalc ([#1402](https://github.com/equinor/ecalc/issues/1402)) ([a8f4bd2](https://github.com/equinor/ecalc/commit/a8f4bd2d54884bf1262111453e2afbf70092f01d))

## [13.1.1](https://github.com/equinor/ecalc/compare/v13.1.0...v13.1.1) (2026-03-04) {/* #1311-2026-03-04 */}


### Bug Fixes {/* #bug-fixes-2 */}

* always export all columns for all timesteps for STP and LTP ([#1401](https://github.com/equinor/ecalc/issues/1401)) ([86fd5ab](https://github.com/equinor/ecalc/commit/86fd5ab1a0de296fa69307aadd16696f8ea6edd5))

## [13.1.0](https://github.com/equinor/ecalc/compare/v13.0.4...v13.1.0) (2026-03-04) {/* #1310-2026-03-04 */}


### Features {/* #features-2 */}

* recirculation loop must be closed, meaning it can not contain splitters or mixers ([#1386](https://github.com/equinor/ecalc/issues/1386)) ([f6c0476](https://github.com/equinor/ecalc/commit/f6c0476845ce7bfb82bd4ce73a4592e3d19d839b))


### Miscellaneous Chores {/* #miscellaneous-chores-2 */}

* approv ISC as comptaible license with LGPL 3.0 ([ff61be7](https://github.com/equinor/ecalc/commit/ff61be7f59620fddb1ebbeaf55ba66b926f248be))
* config for jvm lifecycle py4j ([#1398](https://github.com/equinor/ecalc/issues/1398)) ([a3a64d2](https://github.com/equinor/ecalc/commit/a3a64d2f726b2e0b7b88acba15a34a43e8a5d617))
* implement asv solver ([#1394](https://github.com/equinor/ecalc/issues/1394)) ([0e4083c](https://github.com/equinor/ecalc/commit/0e4083c91db5c06437635b0d20ea86c7f2ae05bc))
* implement common asv compressor train solver ([#1385](https://github.com/equinor/ecalc/issues/1385)) ([6566921](https://github.com/equinor/ecalc/commit/656692188f5d76eae85bacccb696b8cb12edf50d))
* init recirculation to capacity ([e0291a0](https://github.com/equinor/ecalc/commit/e0291a03355014ce68f3eeccf997457568ff565c))
* upgrade dependencies for week 08. Auto-generated by devCalc ([80d5136](https://github.com/equinor/ecalc/commit/80d5136e822dcbe4d266ba368abc6e63527f170f))
* upgrade dependencies for week 09. Auto-generated by devCalc ([#1391](https://github.com/equinor/ecalc/issues/1391)) ([c662c35](https://github.com/equinor/ecalc/commit/c662c353f4665415a22b8c17a639cf97b4f14332))


### Code Refactoring {/* #code-refactoring-1 */}

* add yaml process constraints ([#1376](https://github.com/equinor/ecalc/issues/1376)) ([f591cde](https://github.com/equinor/ecalc/commit/f591cded399250d7fe9314653d79a99dcfe2624f))
* don't manipulate fluids in upstream choke solver ([cadc77c](https://github.com/equinor/ecalc/commit/cadc77cb45d0c329bca8db818061df8d7818eeb1))
* pass func to solver when testing a solution ([5bf15db](https://github.com/equinor/ecalc/commit/5bf15dbbad9afe85a6fc1a744bb8b07bad6a0d3b))

## [13.0.4](https://github.com/equinor/ecalc/compare/v13.0.3...v13.0.4) (2026-02-09) {/* #1304-2026-02-09 */}


### Miscellaneous Chores {/* #miscellaneous-chores-3 */}

* add support for python 3.14, drop support for python 3.11 ([10c2f80](https://github.com/equinor/ecalc/commit/10c2f80f423902b263ca9e1a50a4924870307ad5))
* format and test unexpected license changes properly ([b13645c](https://github.com/equinor/ecalc/commit/b13645c56b3f5fc385d3c05b36516cdba3feda02))


### Code Refactoring {/* #code-refactoring-2 */}

* remove choke from process system ([edee9bc](https://github.com/equinor/ecalc/commit/edee9bc3c46f3f6424a783f6b6eb48e0c781330a))

## [13.0.3](https://github.com/equinor/ecalc/compare/v13.0.2...v13.0.3) (2026-02-05) {/* #1303-2026-02-05 */}


### Documentation {/* #documentation-1 */}

* changelog update for 13.0.x ([#1363](https://github.com/equinor/ecalc/issues/1363)) ([3a4ae71](https://github.com/equinor/ecalc/commit/3a4ae7185912a90264a6c85534047f5fa85a41d2))


### Miscellaneous Chores {/* #miscellaneous-chores-4 */}

* **deps:** bump actions/checkout from 4 to 6 ([6160d88](https://github.com/equinor/ecalc/commit/6160d88101140b10dac4d7167e5996393d29de05))
* init process simulation ([8dc5ed3](https://github.com/equinor/ecalc/commit/8dc5ed3581591fb41646933bd224dfe5eddfb454))
* test uv.lock only dependency scanning ([3f394d6](https://github.com/equinor/ecalc/commit/3f394d6c07a12b76d29a2303f29a438c27452245))
* upgrade dependencies for week 06. Auto-generated by devCalc ([70fb8db](https://github.com/equinor/ecalc/commit/70fb8dbed37bf817988bfdd7a6331c29026bcf5c))


### Code Refactoring {/* #code-refactoring-3 */}

* add yaml process system top level ([#1367](https://github.com/equinor/ecalc/issues/1367)) ([18f5388](https://github.com/equinor/ecalc/commit/18f53881b7228aa07efe36958a4141560528518e))
* add YAML types for inlet streams and fluid model refs ([#1365](https://github.com/equinor/ecalc/issues/1365)) ([06054fa](https://github.com/equinor/ecalc/commit/06054fa83d46fc980c63154c39b6f092ac50f56b))
* make liquid remover inherit from ProcessUnit ([#1372](https://github.com/equinor/ecalc/issues/1372)) ([59706d2](https://github.com/equinor/ecalc/commit/59706d264425777261ce11e4829c22013c557551))
* make temperature setter inherit from ProcessUnit ([#1373](https://github.com/equinor/ecalc/issues/1373)) ([6b847cf](https://github.com/equinor/ecalc/commit/6b847cf5fae26739f5353074f3d06b0230d75b85))
* merge choke and pressure modifier classes ([#1371](https://github.com/equinor/ecalc/issues/1371)) ([c5013ae](https://github.com/equinor/ecalc/commit/c5013aeb998e9fcf01dd5995999de4d6b49e8b1b))
* raise exception when process system is outside capacity ([d1effef](https://github.com/equinor/ecalc/commit/d1effefb9849acbee9c1474b20351c1a2ff2ef5b))
* remove old process system and unit classes ([#1356](https://github.com/equinor/ecalc/issues/1356)) ([3e55c3b](https://github.com/equinor/ecalc/commit/3e55c3b64900e1506fe9d3d0361247529fbd6b10))
* remove shaft from process system ([3b6f818](https://github.com/equinor/ecalc/commit/3b6f818bd7e45a40f8a9a7ee7e4d4c6a89e1a8fc))


### Tests {/* #tests-1 */}

* add choke and speed solver tests ([61c83af](https://github.com/equinor/ecalc/commit/61c83af5b5b8569dfefb308f7a41b05237f71f5f))


### Continuous Integration {/* #continuous-integration-1 */}

* add license scan workflow ([#1341](https://github.com/equinor/ecalc/issues/1341)) ([bf36360](https://github.com/equinor/ecalc/commit/bf3636061a9ed3d63109160b16a11fd588616531))

## [13.0.2](https://github.com/equinor/ecalc/compare/v13.0.1...v13.0.2) (2026-01-29) {/* #1302-2026-01-29 */}


### Bug Fixes {/* #bug-fixes-3 */}

* Add missing GPL license text to LICENSE ([#1349](https://github.com/equinor/ecalc/issues/1349)) ([af09684](https://github.com/equinor/ecalc/commit/af096842a3813ba99528d68f46415040151ec67d))
* issue with nan in elementwise sum ([261aeea](https://github.com/equinor/ecalc/commit/261aeeaac8234fc6d1b2e669f0c2838caa9c60ad))


### Documentation {/* #documentation-2 */}

* remove duplicate classifiers in pyproject.toml ([#1353](https://github.com/equinor/ecalc/issues/1353)) ([97275df](https://github.com/equinor/ecalc/commit/97275df3bfbd918b1b59e90744f2426971192306))


### Miscellaneous Chores {/* #miscellaneous-chores-5 */}

* implement common stream distribution ([6273738](https://github.com/equinor/ecalc/commit/62737382d1e4c1e5f8237921b02008157deed284))
* update changelog ([#1351](https://github.com/equinor/ecalc/issues/1351)) ([014970b](https://github.com/equinor/ecalc/commit/014970bc750aecfd0d11aabf073f236a86245b0f))

## [13.0.1](https://github.com/equinor/ecalc/compare/v13.0.0...v13.0.1) (2026-01-28) {/* #1301-2026-01-28 */}


### Bug Fixes {/* #bug-fixes-4 */}

* unhandled exception ([#1347](https://github.com/equinor/ecalc/issues/1347)) ([31ea3fc](https://github.com/equinor/ecalc/commit/31ea3fc978727f803162bed2d231bd54c85625f2))


### Miscellaneous Chores {/* #miscellaneous-chores-6 */}

* init parallel system yaml ([0f832b0](https://github.com/equinor/ecalc/commit/0f832b0417bab2a5f47480199c2c03036bc2d976))
* upgrade dependencies for week 05. Auto-generated by devCalc ([#1348](https://github.com/equinor/ecalc/issues/1348)) ([4159978](https://github.com/equinor/ecalc/commit/41599787dab011dc5d0ff28252ad960bd7de4a12))

## [13.0.0](https://github.com/equinor/ecalc/compare/v12.2.0...v13.0.0) (2026-01-26) {/* #1300-2026-01-26 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes */}

* remove ADJUSTMENT from FACILITY_INPUTS ([#1339](https://github.com/equinor/ecalc/issues/1339))
* remove ADJUSTMENT from FACILITY_INPUTS ([#1333](https://github.com/equinor/ecalc/issues/1333))
* `--csv` will no longer disable the csv file, `--no-csv` should be used instead.

### Features {/* #features-3 */}

* remove ADJUSTMENT from FACILITY_INPUTS ([#1339](https://github.com/equinor/ecalc/issues/1339)) ([2cdd20e](https://github.com/equinor/ecalc/commit/2cdd20e267d1e12ad1a80d941899d63a52794c64))


### Bug Fixes {/* #bug-fixes-5 */}

* `--csv` will no longer disable the csv file, `--no-csv` should be used instead. ([94ced50](https://github.com/equinor/ecalc/commit/94ced500a56227a43ad29d4c8be131106cec8cf2))
* ensure shaft speed is set correctly after root-finding ([#1325](https://github.com/equinor/ecalc/issues/1325)) ([61c18eb](https://github.com/equinor/ecalc/commit/61c18eb5da44c3b81d02a72ab2dd158719c403b3))


### Reverts {/* #reverts */}

* remove ADJUSTMENT from FACILITY_INPUTS ([#1333](https://github.com/equinor/ecalc/issues/1333)) ([#1336](https://github.com/equinor/ecalc/issues/1336)) ([49fcac6](https://github.com/equinor/ecalc/commit/49fcac6c1957846e3ecc322c26ffe5a36d62bbe1))


### Documentation {/* #documentation-3 */}

* update 12.1 changelog ([5cf8b6e](https://github.com/equinor/ecalc/commit/5cf8b6e6d25c682400c6d1d9de76a75368fe650b))
* update 12.2 changelog ([760b983](https://github.com/equinor/ecalc/commit/760b9836bdb3b26ca3d9d891fffe9946405bc4c7))


### Miscellaneous Chores {/* #miscellaneous-chores-7 */}

* remove duplicate code ([#1328](https://github.com/equinor/ecalc/issues/1328)) ([6a803e3](https://github.com/equinor/ecalc/commit/6a803e3b20856e4ba5e971fd9bcecb506652cb78))
* remove interrogate ([92b701c](https://github.com/equinor/ecalc/commit/92b701c449b575a7ca68d18e56b3d29c7ec1075f))
* remove pdoc and nbconvert ([04f7cbf](https://github.com/equinor/ecalc/commit/04f7cbf4d665b09be7d5ff6ead83ed2d5df88ab1))
* update docs ([cf05eff](https://github.com/equinor/ecalc/commit/cf05eff2fd5bfeafbd0e67f1675ec4692839857c))
* update snapshot ([da0726f](https://github.com/equinor/ecalc/commit/da0726f582d367cae3d6b18dfc151c4396a272ef))
* upgrade dependencies for week 05. Auto-generated by devCalc ([eff2476](https://github.com/equinor/ecalc/commit/eff24768546e101f5313dbda768cc987110fb306))


### Code Refactoring {/* #code-refactoring-4 */}

* assign ports to all compressor models that receive fluid streams ([ecbacfa](https://github.com/equinor/ecalc/commit/ecbacfab11858bc2f503ffffece8249507c170da))
* assign ports to all compressor models with common shaft ([#1291](https://github.com/equinor/ecalc/issues/1291)) ([ecbacfa](https://github.com/equinor/ecalc/commit/ecbacfab11858bc2f503ffffece8249507c170da))
* make ports from splitters and mixers ([ecbacfa](https://github.com/equinor/ecalc/commit/ecbacfab11858bc2f503ffffece8249507c170da))
* merge multiple streams and pressures train into common shaft train ([#1295](https://github.com/equinor/ecalc/issues/1295)) ([2b429a2](https://github.com/equinor/ecalc/commit/2b429a2192fb57e79f98cc12890a6998c89119f6))
* move category enums to presentation/yaml ([d04949a](https://github.com/equinor/ecalc/commit/d04949ac943e97c3739a7cd2403d0192655ba34f))
* move NodeInfo ([f68980a](https://github.com/equinor/ecalc/commit/f68980ae49762daa48af651e82d11c3480380aed))
* remove ADJUSTMENT from FACILITY_INPUTS ([#1333](https://github.com/equinor/ecalc/issues/1333)) ([334d343](https://github.com/equinor/ecalc/commit/334d3438da18b4f7ed60560ee35fa47749899b86))
* remove common base in dto ([b7e5596](https://github.com/equinor/ecalc/commit/b7e55963fad83d8eea3f8fbe442f561ed2881b77))
* remove ResultOptions ([aa9cd0d](https://github.com/equinor/ecalc/commit/aa9cd0d5eadcb7b941c83d87a1604c50c98ec54f))
* remove unused array type ([a7aeabd](https://github.com/equinor/ecalc/commit/a7aeabd272c14e794113123054637f13bb28993a))
* rename NodeInfo to ContainerInfo ([20ce886](https://github.com/equinor/ecalc/commit/20ce88642772874351610dd3123434e00e16b110))
* update compress to accept only FluidStream argument ([#1307](https://github.com/equinor/ecalc/issues/1307)) ([db48551](https://github.com/equinor/ecalc/commit/db48551292b8e46970a5dbf50554d2d1127ae697))
* use setter for asv recirculation instead of passing values ([#1283](https://github.com/equinor/ecalc/issues/1283)) ([da0726f](https://github.com/equinor/ecalc/commit/da0726f582d367cae3d6b18dfc151c4396a272ef))

## [12.2.0](https://github.com/equinor/ecalc/compare/v12.1.11...v12.2.0) (2026-01-14) {/* #1220-2026-01-14 */}


### Features {/* #features-4 */}

* add configurable cache sizes for NeqSimFluidService ([#1314](https://github.com/equinor/ecalc/issues/1314)) ([5b4fcf3](https://github.com/equinor/ecalc/commit/5b4fcf3cb1190c6c7a6cacc7ab8af73f06a9e6b2))


### Bug Fixes {/* #bug-fixes-6 */}

* filter out energy containers if no energy usage model ([6915085](https://github.com/equinor/ecalc/commit/6915085543c616e86c6f527644b349dd27664a51))


### Miscellaneous Chores {/* #miscellaneous-chores-8 */}

* remove types-requests ([c5def57](https://github.com/equinor/ecalc/commit/c5def572bad6f9ec05448cd1d722831b499e7b72))
* upgrade uv to v9 ([#1313](https://github.com/equinor/ecalc/issues/1313)) ([97fa7d8](https://github.com/equinor/ecalc/commit/97fa7d8720faecb1708f44acbc7ac454188a0716))


### Code Refactoring {/* #code-refactoring-5 */}

* move serializable chart ([69f4f8b](https://github.com/equinor/ecalc/commit/69f4f8bb6a0f0f61995f45de4f62b1ba9fe27677))
* pure dataclass Fluid architecture with two-level caching ([#1294](https://github.com/equinor/ecalc/issues/1294)) ([fe52fca](https://github.com/equinor/ecalc/commit/fe52fcaa6ecf280652c25cea3e091266b6b7cfa9))
* remove emission noise ([7450d50](https://github.com/equinor/ecalc/commit/7450d50c17e1a167fc94fbd639ede0f2fc9b2bd8))


### Tests {/* #tests-2 */}

* update multiple streams speed assert ([#1319](https://github.com/equinor/ecalc/issues/1319)) ([70fa228](https://github.com/equinor/ecalc/commit/70fa228f66d1276775e86772eaa249291a4fcf8e))

## [12.1.11](https://github.com/equinor/ecalc/compare/v12.1.10...v12.1.11) (2026-01-08) {/* #12111-2026-01-08 */}


### Bug Fixes {/* #bug-fixes-7 */}

* handle small negative rates in splitter due to floating precision issues ([#1305](https://github.com/equinor/ecalc/issues/1305)) ([7a34ad2](https://github.com/equinor/ecalc/commit/7a34ad2de899e5b7e74f28e4908fd3d6b400a276))
* incorrect usage of pressure exception ([#1310](https://github.com/equinor/ecalc/issues/1310)) ([e78af71](https://github.com/equinor/ecalc/commit/e78af7188a0aa071e83eaa066d4a492d491e34ab))
* incorrect usage of pressure exception pt. 2 ([#1311](https://github.com/equinor/ecalc/issues/1311)) ([3a12299](https://github.com/equinor/ecalc/commit/3a12299dddb78981632285dfb050a782d8a2c025))


### Miscellaneous Chores {/* #miscellaneous-chores-9 */}

* add docstrings ([7a34ad2](https://github.com/equinor/ecalc/commit/7a34ad2de899e5b7e74f28e4908fd3d6b400a276))
* allow core to approve changelog entries in draft ([#1308](https://github.com/equinor/ecalc/issues/1308)) ([1459f9b](https://github.com/equinor/ecalc/commit/1459f9b3bcfd48e910ae8de3072a7ef06bedac70))
* enable ruff for tests folder ([293a3b4](https://github.com/equinor/ecalc/commit/293a3b4df63e49dfb01b6fc6e7b1997b38230801))


### Code Refactoring {/* #code-refactoring-6 */}

* remove frequency from YamlModel ([c2b8f41](https://github.com/equinor/ecalc/commit/c2b8f415ad037a0d03fba2f0bbde29776b4066ef))
* restructure errors ([f66e321](https://github.com/equinor/ecalc/commit/f66e3212bb472621c80724067b4c3941a8a527b5))

## [12.1.10](https://github.com/equinor/ecalc/compare/v12.1.9...v12.1.10) (2026-01-06) {/* #12110-2026-01-06 */}


### Documentation {/* #documentation-4 */}

* remove notebook examples ([c00aff2](https://github.com/equinor/ecalc/commit/c00aff2fe3d26973d74bdc6491a69dcbf22eb53f))


### Miscellaneous Chores {/* #miscellaneous-chores-10 */}

* **deps:** bump actions/download-artifact from 6 to 7 ([3536a31](https://github.com/equinor/ecalc/commit/3536a3124b2215543e094635976bbf308885fde1))
* **deps:** bump actions/upload-artifact from 5 to 6 ([6b4fdf5](https://github.com/equinor/ecalc/commit/6b4fdf549c05189bf52adbe203d8d4568c19358d))
* update changelog ([#1299](https://github.com/equinor/ecalc/issues/1299)) ([424ee7d](https://github.com/equinor/ecalc/commit/424ee7d27d3ff1cfb1bf9e7c5a96068fe60b99b4))
* upgrade dependencies for week 02. Auto-generated by devCalc ([#1301](https://github.com/equinor/ecalc/issues/1301)) ([c56ed10](https://github.com/equinor/ecalc/commit/c56ed10595b5b378e375ddc9699b312f80c377a7))


### Code Refactoring {/* #code-refactoring-7 */}

* results mapping ([c42ee8f](https://github.com/equinor/ecalc/commit/c42ee8f6fd8ed7ba861e42ba6d9d907d78a5e312))


### Tests {/* #tests-3 */}

* patch uuid4 ([acd1219](https://github.com/equinor/ecalc/commit/acd1219e41cc541a15e0f87b8226192d56106a23))

## [12.1.9](https://github.com/equinor/ecalc/compare/v12.1.8...v12.1.9) (2025-12-30) {/* #1219-2025-12-30 */}


### Miscellaneous Chores {/* #miscellaneous-chores-11 */}

* don't return emission results ([b92ce5c](https://github.com/equinor/ecalc/commit/b92ce5c9da3a4f8661e1a0fe110e0c298cea07e0))
* upgrade dependencies for week 01. Auto-generated by devCalc ([#1296](https://github.com/equinor/ecalc/issues/1296)) ([472fa10](https://github.com/equinor/ecalc/commit/472fa105ad3cfe6d18e381896dd582711a0833c1))
* upgrade pre commit to latest ([#1297](https://github.com/equinor/ecalc/issues/1297)) ([e8fc4d7](https://github.com/equinor/ecalc/commit/e8fc4d733f346a324c3d7753bfbe1dfaa52059ae))


### Tests {/* #tests-4 */}

* add x86 mark for tests dependent on arch ([f38eefd](https://github.com/equinor/ecalc/commit/f38eefdc1d4a61654dc36cf75612cec2d5977b05))

## [12.1.8](https://github.com/equinor/ecalc/compare/v12.1.7...v12.1.8) (2025-12-16) {/* #1218-2025-12-16 */}


### Miscellaneous Chores {/* #miscellaneous-chores-12 */}

* upgrade dependencies for week 51. Auto-generated by devCalc ([#1288](https://github.com/equinor/ecalc/issues/1288)) ([d353f52](https://github.com/equinor/ecalc/commit/d353f525646c13b2f6ec959b2f1173f9813b51c3))

## [12.1.7](https://github.com/equinor/ecalc/compare/v12.1.6...v12.1.7) (2025-12-15) {/* #1217-2025-12-15 */}


### Bug Fixes {/* #bug-fixes-8 */}

* resampling of rate for a long period into rates for shorter periods ([#1285](https://github.com/equinor/ecalc/issues/1285)) ([8ab60be](https://github.com/equinor/ecalc/commit/8ab60be6025013c6717ec8efc8750a28f5d9d991))


### Code Refactoring {/* #code-refactoring-8 */}

* clarify installation result mapping ([123981f](https://github.com/equinor/ecalc/commit/123981f809f0e24048c9cb4861673232607c13c5))
* introduce splitter and mixer process units within compressor stage ([#1245](https://github.com/equinor/ecalc/issues/1245)) ([e4fce9e](https://github.com/equinor/ecalc/commit/e4fce9e56fbe9f0b5b2b989365e02ac3bfd1a904))

## [12.1.6](https://github.com/equinor/ecalc/compare/v12.1.5...v12.1.6) (2025-12-09) {/* #1216-2025-12-09 */}


### Miscellaneous Chores {/* #miscellaneous-chores-13 */}

* upgrade dependencies for week 50. Auto-generated by devCalc ([#1278](https://github.com/equinor/ecalc/issues/1278)) ([d1ff3d3](https://github.com/equinor/ecalc/commit/d1ff3d31d766d713e6250aa68174dc2d35a46642))

## [12.1.5](https://github.com/equinor/ecalc/compare/v12.1.4...v12.1.5) (2025-12-09) {/* #1215-2025-12-09 */}


### Bug Fixes {/* #bug-fixes-9 */}

* handle domain validation exception for get_periods ([1ecbece](https://github.com/equinor/ecalc/commit/1ecbecef8b655a76d40fc91acf2012581a0bb464))


### Code Refactoring {/* #code-refactoring-9 */}

* detach evaluation input registration from model registration ([822c3e1](https://github.com/equinor/ecalc/commit/822c3e1d14024928239cc4e17afb8a43010f2acd))

## [12.1.4](https://github.com/equinor/ecalc/compare/v12.1.3...v12.1.4) (2025-12-08) {/* #1214-2025-12-08 */}


### Bug Fixes {/* #bug-fixes-10 */}

* crash on error message creation ([1e0923d](https://github.com/equinor/ecalc/commit/1e0923d2d05ae579fc421a019e0cb3a642435464))


### Code Refactoring {/* #code-refactoring-10 */}

* rename evaluation input args for clarity ([#1269](https://github.com/equinor/ecalc/issues/1269)) ([a592620](https://github.com/equinor/ecalc/commit/a592620fd9081ab0086613a0e26c6cf32a3bf5ab))

## [12.1.3](https://github.com/equinor/ecalc/compare/v12.1.2...v12.1.3) (2025-12-04) {/* #1213-2025-12-04 */}


### Bug Fixes {/* #bug-fixes-11 */}

* avoid crash when chart_type does not exist ([0df862b](https://github.com/equinor/ecalc/commit/0df862bcb61afe92f7c0e671fdbf4ed5355acfef))
* issue with expression validation in genset and venting emitter ([c911a10](https://github.com/equinor/ecalc/commit/c911a10b7fb05fe11b9d2730442a59715016eb2c))
* make sure that the end date comes after the start date ([#1259](https://github.com/equinor/ecalc/issues/1259)) ([1e34bbd](https://github.com/equinor/ecalc/commit/1e34bbd57694bc1515425b49b7c4b03936f5c0dc))


### Miscellaneous Chores {/* #miscellaneous-chores-14 */}

* enable docusaurus faster ([e98db69](https://github.com/equinor/ecalc/commit/e98db69914f3d103a625f55cc8933b1c8420810a))
* fix publish docs ([2c53a80](https://github.com/equinor/ecalc/commit/2c53a808ff93aa79cfdc6af8bdb5ea01407ab845))
* separate build and test for docs ([202cd9f](https://github.com/equinor/ecalc/commit/202cd9f0ae28d483ce7f740c9a82ea5355e6145d))
* separate dependency install and build in docs publish ([7b7de39](https://github.com/equinor/ecalc/commit/7b7de39b5f335c74d94ffce80356f6ca635fdded))
* upgrade dependencies for week 48. Auto-generated by devCalc ([#1254](https://github.com/equinor/ecalc/issues/1254)) ([164f855](https://github.com/equinor/ecalc/commit/164f8556f9818b8a496ec1c98bf272e2bb5d20a3))

## [12.1.2](https://github.com/equinor/ecalc/compare/v12.1.1...v12.1.2) (2025-11-27) {/* #1212-2025-11-27 */}


### Bug Fixes {/* #bug-fixes-12 */}

* handle multistream compressor in turbine model check ([#1253](https://github.com/equinor/ecalc/issues/1253)) ([f1c75b8](https://github.com/equinor/ecalc/commit/f1c75b8dcd744485b8834fc3212f2efd2d964759))


### Continuous Integration {/* #continuous-integration-2 */}

* update workflows to follow our new guidelines for gh actions ([#1250](https://github.com/equinor/ecalc/issues/1250)) ([b2630f2](https://github.com/equinor/ecalc/commit/b2630f2343c47abb1890c9c3ba94acd110415e4f))

## [12.1.1](https://github.com/equinor/ecalc/compare/v12.1.0...v12.1.1) (2025-11-26) {/* #1211-2025-11-26 */}


### Miscellaneous Chores {/* #miscellaneous-chores-15 */}

* upgrade dependencies for week 48. Auto-generated by devCalc ([8ac6021](https://github.com/equinor/ecalc/commit/8ac6021e62ca0638b4c349410a44a9bc222406b9))

## [12.1.0](https://github.com/equinor/ecalc/compare/v12.0.4...v12.1.0) (2025-11-25) {/* #1210-2025-11-25 */}


### Features {/* #features-5 */}

* include control margin line in chart ([65b6edb](https://github.com/equinor/ecalc/commit/65b6edbd49664380e844ca5ab1c7ddf93914445a))


### Bug Fixes {/* #bug-fixes-13 */}

* pin version of inline-snapshot for vscode test runner fix ([#1231](https://github.com/equinor/ecalc/issues/1231)) ([d1b4247](https://github.com/equinor/ecalc/commit/d1b42478dfb1503101a69a27a744f15bd3203f2b))


### Miscellaneous Chores {/* #miscellaneous-chores-16 */}

* **deps:** bump actions/checkout from 5 to 6 ([dc24889](https://github.com/equinor/ecalc/commit/dc24889e35be726f8a02872fbd2dc258bb9b9e21))
* remove check_for_undefined_stages method ([#1236](https://github.com/equinor/ecalc/issues/1236)) ([d6b969e](https://github.com/equinor/ecalc/commit/d6b969ed44d483ceafd666e968d994bdd14d9cd7))
* upgrade dependencies for week 47. Auto-generated by devCalc ([#1233](https://github.com/equinor/ecalc/issues/1233)) ([6039add](https://github.com/equinor/ecalc/commit/6039adde4ae5d8bad9bb9ae21319bf6863fb3daa))


### Code Refactoring {/* #code-refactoring-11 */}

* don't return energy results ([e574997](https://github.com/equinor/ecalc/commit/e574997c6e2c077df2a34a8182b21db2bbe43049))
* remove CompressorModel interface ([#1238](https://github.com/equinor/ecalc/issues/1238)) ([113d60e](https://github.com/equinor/ecalc/commit/113d60ed5866ab6701e192bac5cc5df5b9de34a2))


### Continuous Integration {/* #continuous-integration-3 */}

* add cooldown settings to Dependabot configuration ([#1240](https://github.com/equinor/ecalc/issues/1240)) ([0faff30](https://github.com/equinor/ecalc/commit/0faff30ffd6ae41f1716a3eb87d7b543fda14e6c))
* change CODEOWNERS for npmrc and package-lock.json ([#1234](https://github.com/equinor/ecalc/issues/1234)) ([7fd6af8](https://github.com/equinor/ecalc/commit/7fd6af856df65b35aa5b62492ee34abbedfc1ab7))

## [12.0.4](https://github.com/equinor/ecalc/compare/v12.0.3...v12.0.4) (2025-11-17) {/* #1204-2025-11-17 */}


### Bug Fixes {/* #bug-fixes-14 */}

* dates as valid date header ([#1228](https://github.com/equinor/ecalc/issues/1228)) ([f8e8b25](https://github.com/equinor/ecalc/commit/f8e8b259864c8ac062144438645c3933ff4f93f4))
* fluid factory missing in consumer system component ([#1230](https://github.com/equinor/ecalc/issues/1230)) ([57ad0bd](https://github.com/equinor/ecalc/commit/57ad0bd0571a37ebe78c3671c762bfbb492df2ca))
* use adjusted compressor chart curves in core ([#1226](https://github.com/equinor/ecalc/issues/1226)) ([3d20d26](https://github.com/equinor/ecalc/commit/3d20d26885d5b1b085ed622efa51cb5f1b57b5c3))


### Miscellaneous Chores {/* #miscellaneous-chores-17 */}

* remove unused code ([#1227](https://github.com/equinor/ecalc/issues/1227)) ([566bd5b](https://github.com/equinor/ecalc/commit/566bd5b595df33b5b123ef8f4de6cf3e4fc381ff))


### Code Refactoring {/* #code-refactoring-12 */}

* send process units into stage ([#1221](https://github.com/equinor/ecalc/issues/1221)) ([7e72367](https://github.com/equinor/ecalc/commit/7e72367f1bdf1880ff3499f2f04b1996f905326b))


### Tests {/* #tests-5 */}

* add test that validates NO neqsim usage during validate_for_run ([#1224](https://github.com/equinor/ecalc/issues/1224)) ([b940361](https://github.com/equinor/ecalc/commit/b940361b59974124e72e024ed55e0e08b6bac8ea))

## [12.0.3](https://github.com/equinor/ecalc/compare/v12.0.2...v12.0.3) (2025-11-13) {/* #1203-2025-11-13 */}


### Bug Fixes {/* #bug-fixes-15 */}

* do not validate number of curves for generic from input chart ([#1223](https://github.com/equinor/ecalc/issues/1223)) ([1ed1bc8](https://github.com/equinor/ecalc/commit/1ed1bc8b1ee024c470727a3d66f9e67227b5f893))


### Code Refactoring {/* #code-refactoring-13 */}

* move interstagepressurecontrol ([#1220](https://github.com/equinor/ecalc/issues/1220)) ([15580b6](https://github.com/equinor/ecalc/commit/15580b62f345de7cf2b3e7f18c2dd05f7d23a9e7))

## [12.0.2](https://github.com/equinor/ecalc/compare/v12.0.1...v12.0.2) (2025-11-12) {/* #1202-2025-11-12 */}


### Bug Fixes {/* #bug-fixes-16 */}

* add maximum power check for simplified compressor trains ([#837](https://github.com/equinor/ecalc/issues/837)) ([8e9cbbc](https://github.com/equinor/ecalc/commit/8e9cbbc609f1bb3eff68c2cbaad80569516985fd))
* conditions venting emitters not working ([#1215](https://github.com/equinor/ecalc/issues/1215)) ([05a4fdc](https://github.com/equinor/ecalc/commit/05a4fdcb8767e255090039888716d9dcb611812b))


### Miscellaneous Chores {/* #miscellaneous-chores-18 */}

* remove unused code ([#1216](https://github.com/equinor/ecalc/issues/1216)) ([b24a2fc](https://github.com/equinor/ecalc/commit/b24a2fc6b2c8871665363b7804330f9f42efc0e1))
* upgrade dependencies for week 46. Auto-generated by devCalc ([#1218](https://github.com/equinor/ecalc/issues/1218)) ([03f0358](https://github.com/equinor/ecalc/commit/03f03583d3b092288470ee06a329cd72a22d8ec8))


### Code Refactoring {/* #code-refactoring-14 */}

* add ChartData interface ([17f3e5b](https://github.com/equinor/ecalc/commit/17f3e5b157913d7b68395f1abdd5401084c0eb86))
* remove ChartDTO and ChartCurveDTO from domain layer ([#1214](https://github.com/equinor/ecalc/issues/1214)) ([f0e5be9](https://github.com/equinor/ecalc/commit/f0e5be987b43deff82aef72d0ca7d232517c94fa))
* remove GenericFromDesignPoint intermediate class ([d605b54](https://github.com/equinor/ecalc/commit/d605b54b57102845bb3410ed62177f97e5e83f96))
* split compressor train models and fluid factory ([#1195](https://github.com/equinor/ecalc/issues/1195)) ([20683fd](https://github.com/equinor/ecalc/commit/20683fdeb15a922798fd0ff8eca34926240e48da))

## [12.0.1](https://github.com/equinor/ecalc/compare/v12.0.0...v12.0.1) (2025-11-04) {/* #1201-2025-11-04 */}


### Bug Fixes {/* #bug-fixes-17 */}

* issue with compressor with turbine in a system with crossover ([83312ee](https://github.com/equinor/ecalc/commit/83312eec1de4c31443e61f48e797314b3a45a0cf))
* return nan instead of zero for stage results when no stream ([418218a](https://github.com/equinor/ecalc/commit/418218ad8d0c6cb7362a7443c8fb83768557d751))
* use correct stage outlet for train property ([692aeb7](https://github.com/equinor/ecalc/commit/692aeb71ef103343c5e1f57f6a74ce420e4bcbcc))
* validation of compressor system when compressor chart is invalid or does not exist ([#1206](https://github.com/equinor/ecalc/issues/1206)) ([f343c5d](https://github.com/equinor/ecalc/commit/f343c5d7438942823074e90d22078fdeafaa9c63))


### Documentation {/* #documentation-5 */}

* bigger header on CLI section ([544dc2a](https://github.com/equinor/ecalc/commit/544dc2ad8082d44fe5173aea100111e7fcb0a2e8))
* prepare release of libecalc v12.0.0 ([#1200](https://github.com/equinor/ecalc/issues/1200)) ([1557248](https://github.com/equinor/ecalc/commit/15572487d977a18de3f378845171903342d25920))


### Miscellaneous Chores {/* #miscellaneous-chores-19 */}

* improve operational settings validation error message ([#1202](https://github.com/equinor/ecalc/issues/1202)) ([18f20dd](https://github.com/equinor/ecalc/commit/18f20ddcc579136364604a66f8660858b05546d8))
* upgrade dependencies for week 45. Auto-generated by devCalc ([85274cd](https://github.com/equinor/ecalc/commit/85274cd70824ad01c9297aec8b9d8c3b4ac66127))


### Code Refactoring {/* #code-refactoring-15 */}

* introduce internal process units inside a compressor train stage ([#1148](https://github.com/equinor/ecalc/issues/1148)) ([dccba45](https://github.com/equinor/ecalc/commit/dccba4525c260486fb7665f7fbf47e0e00f3a135))
* introduce shaft object for common shaft compressor trains ([#1089](https://github.com/equinor/ecalc/issues/1089)) ([3e0a024](https://github.com/equinor/ecalc/commit/3e0a02411d82d58d344238df4af9815a035b5419))
* single timestep to list mapping of compressor results ([fab4a17](https://github.com/equinor/ecalc/commit/fab4a17234e293d5224653268c502a4fae625d2e))


### Continuous Integration {/* #continuous-integration-4 */}

* disable trigger external workflow until audited ([7cb19f4](https://github.com/equinor/ecalc/commit/7cb19f43621788f3d227ca65b4e8863add7387d3))
* remove invalid data ([#1205](https://github.com/equinor/ecalc/issues/1205)) ([1b99dcb](https://github.com/equinor/ecalc/commit/1b99dcb191bc7caeefdda1943f7b60d94b3ec568))
* trigger external workflow on push to main in this repo ([#1204](https://github.com/equinor/ecalc/issues/1204)) ([895a2c0](https://github.com/equinor/ecalc/commit/895a2c02f11fdfde10b3a6c19a93f4a602bc850e))

## [12.0.0](https://github.com/equinor/ecalc/compare/v11.1.3...v12.0.0) (2025-10-29) {/* #1200-2025-10-29 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-1 */}

* disallow simplified compressor trains with unknown charts or unknown stages in a compressor system ([#1175](https://github.com/equinor/ecalc/issues/1175))

### Features {/* #features-6 */}

* also disallow compressor with turbine with unknown charts or stages in compressor system ([#1196](https://github.com/equinor/ecalc/issues/1196)) ([dfbedbc](https://github.com/equinor/ecalc/commit/dfbedbc5af4e26de234659c616c3424f221a7c7d))
* disallow simplified compressor trains with unknown charts or unknown stages in a compressor system ([#1175](https://github.com/equinor/ecalc/issues/1175)) ([5692088](https://github.com/equinor/ecalc/commit/5692088db81fa5fc70c8a12efe46cfb91d76ef4a))


### Miscellaneous Chores {/* #miscellaneous-chores-20 */}

* **deps:** bump actions/download-artifact from 5 to 6 ([af3ac57](https://github.com/equinor/ecalc/commit/af3ac57c9580eb2ff6cae7b4bb64e64aefd271ac))
* **deps:** bump actions/upload-artifact from 4 to 5 ([88dd722](https://github.com/equinor/ecalc/commit/88dd722c1c35075cde8aecd7fe2004045cbd0f54))
* remove snyk references ([#1194](https://github.com/equinor/ecalc/issues/1194)) ([396ef52](https://github.com/equinor/ecalc/commit/396ef524871cc8e8745545841bce045fe011d83f))
* set default neqsim implementation back to py4j again ([#1187](https://github.com/equinor/ecalc/issues/1187)) ([d31e0bb](https://github.com/equinor/ecalc/commit/d31e0bb4f788e234ffd9265d80d8786668788cd2))
* update snapshots ([dfbedbc](https://github.com/equinor/ecalc/commit/dfbedbc5af4e26de234659c616c3424f221a7c7d))
* upgrade dependencies for week 44. Auto-generated by devCalc ([#1199](https://github.com/equinor/ecalc/issues/1199)) ([686e257](https://github.com/equinor/ecalc/commit/686e257a9825d0e72ff7f2d6b5aa973aa164f11c))


### Code Refactoring {/* #code-refactoring-16 */}

* add EnergyResult definition ([b09f34c](https://github.com/equinor/ecalc/commit/b09f34c003c638fe973d594db97de683aebed67e))
* **pump:** simplify key methods in pump to use single values ([#1180](https://github.com/equinor/ecalc/issues/1180)) ([e359bf8](https://github.com/equinor/ecalc/commit/e359bf8105e4f8fced2e0374e45f9175a0a2d307))

## [11.1.3](https://github.com/equinor/ecalc/compare/v11.1.2...v11.1.3) (2025-10-22) {/* #1113-2025-10-22 */}


### Miscellaneous Chores {/* #miscellaneous-chores-21 */}

* upgrade dependencies for week 43. Auto-generated by devCalc ([72296f7](https://github.com/equinor/ecalc/commit/72296f709175ac1a336efa076496fa45613c09f4))


### Code Refactoring {/* #code-refactoring-17 */}

* clarify source of results in consumer function ([c260ba3](https://github.com/equinor/ecalc/commit/c260ba3252b1876a2b0f57b29ae889a9158e83f6))
* clarify source of results in system consumer function ([1b13f8b](https://github.com/equinor/ecalc/commit/1b13f8bb4d1f623a9186cc003c13fe7342c679d2))
* remove mapping in consumer ([0d63382](https://github.com/equinor/ecalc/commit/0d633821c145134e7ea767907f51e24d86ce4144))
* remove unnecessary base result ([b748cce](https://github.com/equinor/ecalc/commit/b748cce02517a3cb153157976fedad1a0e8cc05e))
* simplify emission results in core ([d2aeef8](https://github.com/equinor/ecalc/commit/d2aeef80a9ebf743e5ae303db2d561e8196f64d6))

## [11.1.2](https://github.com/equinor/ecalc/compare/v11.1.1...v11.1.2) (2025-10-17) {/* #1112-2025-10-17 */}


### Bug Fixes {/* #bug-fixes-18 */}

* upload error on empty model item in YAML ([#1173](https://github.com/equinor/ecalc/issues/1173)) ([95d4fca](https://github.com/equinor/ecalc/commit/95d4fca1f7e4df7c6a00143c13fb23aeaa53cb41))


### Documentation {/* #documentation-6 */}

* clarify effect of change for gensets ([ed64e36](https://github.com/equinor/ecalc/commit/ed64e36a6f48492052714702ef82320f5a0821bb))
* highlight importance of debug with data defined frequency ([7b6a6d7](https://github.com/equinor/ecalc/commit/7b6a6d744322ee954f36fa9bddb43ae163f33c2a))
* prepare release of libecalc v11.1.1 ([#1163](https://github.com/equinor/ecalc/issues/1163)) ([708a710](https://github.com/equinor/ecalc/commit/708a710958743e6f6c4535d992a8e5474935f618))
* removed 'Course Material'-pages ([#1171](https://github.com/equinor/ecalc/issues/1171)) ([f028071](https://github.com/equinor/ecalc/commit/f028071fb3c748a9d1ac2ed9147071bf566f2362))


### Miscellaneous Chores {/* #miscellaneous-chores-22 */}

* add details to pr template ([300af86](https://github.com/equinor/ecalc/commit/300af869b6d171621de20496a4a16a80c4ba13b9))
* **deps:** bump actions/setup-node from 5 to 6 ([a89c682](https://github.com/equinor/ecalc/commit/a89c6825e46520fd6cbbc59c3f3f43a6c90bc9ac))
* **deps:** bump astral-sh/setup-uv from 6 to 7 ([#1167](https://github.com/equinor/ecalc/issues/1167)) ([a48f61c](https://github.com/equinor/ecalc/commit/a48f61c9287d3bcd37ff592faf15732cb81d9fdb))
* improve error message for timeseries ([#1166](https://github.com/equinor/ecalc/issues/1166)) ([f58be89](https://github.com/equinor/ecalc/commit/f58be89e4d11b5a37186d031922bf90559b62bbb))
* update config to use GHAS ([#1165](https://github.com/equinor/ecalc/issues/1165)) ([978f19b](https://github.com/equinor/ecalc/commit/978f19b9cb7a126cbc121930711542bdd15174f2))
* update node for docs devcontainer ([b624383](https://github.com/equinor/ecalc/commit/b624383dd6b2e39a5b68f5d6d89b0dd70cabce71))
* upgrade dependencies for week 41 ([#1168](https://github.com/equinor/ecalc/issues/1168)) ([64a267b](https://github.com/equinor/ecalc/commit/64a267b0adbacc7a8f47463d36c13abaeb42aea4))
* upgrade dependencies for week 42. Auto-generated by devCalc ([#1170](https://github.com/equinor/ecalc/issues/1170)) ([5614793](https://github.com/equinor/ecalc/commit/56147938adf297c37a5a1d33289050b3ff2a2cdc))

## [11.1.1](https://github.com/equinor/ecalc/compare/v11.1.0...v11.1.1) (2025-10-01) {/* #1111-2025-10-01 */}


### Documentation {/* #documentation-7 */}

* changelog for libecalc v11.1.0 ([#1152](https://github.com/equinor/ecalc/issues/1152)) ([9180b02](https://github.com/equinor/ecalc/commit/9180b02c0107b5c3d54058868f5a7bf0332b3d85))
* clarify CONDITIONS ([6feb607](https://github.com/equinor/ecalc/commit/6feb607a623bbfda473aa266a046ae19741dbfad))


### Miscellaneous Chores {/* #miscellaneous-chores-23 */}

* upgrade dependencies for week 40. Auto-generated by devCalc ([8b2828e](https://github.com/equinor/ecalc/commit/8b2828eed36f8e35983347e27bbf75d96f462a3b))


### Code Refactoring {/* #code-refactoring-18 */}

* remove classes/methods in consumer system ([846747c](https://github.com/equinor/ecalc/commit/846747ca42b800d0df3fa1ff846ef05c23ea8be5))
* remove extend methods ([b5f5ac9](https://github.com/equinor/ecalc/commit/b5f5ac97759034b1f167d67aaf5d2106073d3ae8))

## [11.1.0](https://github.com/equinor/ecalc/compare/v11.0.0...v11.1.0) (2025-09-29) {/* #1110-2025-09-29 */}


### Features {/* #features-7 */}

* include invalid data in pump model plot ([#792](https://github.com/equinor/ecalc/issues/792)) ([a30aa6d](https://github.com/equinor/ecalc/commit/a30aa6d081561e2bf396d856d6dbaaa339f859cd))


### Bug Fixes {/* #bug-fixes-19 */}

* upgrade @mdx-js/react from 3.1.0 to 3.1.1 ([#1137](https://github.com/equinor/ecalc/issues/1137)) ([e603b56](https://github.com/equinor/ecalc/commit/e603b56e26a35c19f5238d033f95c2395b65b449))


### Documentation {/* #documentation-8 */}

* Create v10.0 to v11.0.md ([362d5db](https://github.com/equinor/ecalc/commit/362d5db12e36298231c16b5cf93a4d8a8ed47cb9))
* Update v11-0.md ([f849cc2](https://github.com/equinor/ecalc/commit/f849cc2bcc46af003ebc2b689dd1b315d8f04588))


### Miscellaneous Chores {/* #miscellaneous-chores-24 */}

* change default neqsim engine to jpype ([#1150](https://github.com/equinor/ecalc/issues/1150)) ([3b5923b](https://github.com/equinor/ecalc/commit/3b5923b9aa551206572b394bd5a7c3e746888026))
* remove deprecation and future warnings in compressor sampled related to numpy and pandas ([#1140](https://github.com/equinor/ecalc/issues/1140)) ([e4e3139](https://github.com/equinor/ecalc/commit/e4e3139e581f99ec5aca6fa5285e0b3ad2aea283))
* remove incorrect none typing ([#1097](https://github.com/equinor/ecalc/issues/1097)) ([6cdc8b1](https://github.com/equinor/ecalc/commit/6cdc8b13dcc4f9475bd032d3c1ddb5afbb583149))
* Rename v10.0 to v11.0.md to v10.0_to_v11.0.md ([b5fc2dd](https://github.com/equinor/ecalc/commit/b5fc2ddc0c2798ccdb2206f6d6ba32367c20fe74))
* update and move some tests ([9fb9d74](https://github.com/equinor/ecalc/commit/9fb9d74b87334a90b3db73a41c742acadf8273d2))
* update snapshots and tests ([a30aa6d](https://github.com/equinor/ecalc/commit/a30aa6d081561e2bf396d856d6dbaaa339f859cd))
* update tests ([41d6c11](https://github.com/equinor/ecalc/commit/41d6c11d7041d7766193ca90624ca75557b1bef3))
* upgrade dependencies for week 39. Auto-generated by devCalc ([#1138](https://github.com/equinor/ecalc/issues/1138)) ([85f7ca6](https://github.com/equinor/ecalc/commit/85f7ca6600afb819824933b28227531dc0c80bd4))


### Code Refactoring {/* #code-refactoring-19 */}

* merge single speed and variable speed common shaft compressor trains ([#1136](https://github.com/equinor/ecalc/issues/1136)) ([9fb9d74](https://github.com/equinor/ecalc/commit/9fb9d74b87334a90b3db73a41c742acadf8273d2))
* move stage evaluation code from simplified train to stage ([#1145](https://github.com/equinor/ecalc/issues/1145)) ([41d6c11](https://github.com/equinor/ecalc/commit/41d6c11d7041d7766193ca90624ca75557b1bef3))
* remove EnergyModelType class ([#1144](https://github.com/equinor/ecalc/issues/1144)) ([b24acb3](https://github.com/equinor/ecalc/commit/b24acb3252e4696644a9bbe2d6bb0563bc1045fc))


### Continuous Integration {/* #continuous-integration-5 */}

* readd support for distributing tests by runtimes ([#1146](https://github.com/equinor/ecalc/issues/1146)) ([34b4ab7](https://github.com/equinor/ecalc/commit/34b4ab7316de8f4d493ab245a461252f7e817d56))
* Update pull_request_template.md ([eae32c3](https://github.com/equinor/ecalc/commit/eae32c352fa64aae0fac0c9c5f3df7e12b8d2a03))

## [11.0.0](https://github.com/equinor/ecalc/compare/v10.0.23...v11.0.0) (2025-09-18) {/* #1100-2025-09-18 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-2 */}

* references must be unique across FACILITY_INPUTS, MODELS and FUEL_TYPES. Previously FUEL_TYPES was not included in this.

### Features {/* #features-8 */}

* experimental introduction of alternative neqsim impl ([#1120](https://github.com/equinor/ecalc/issues/1120)) ([45affd6](https://github.com/equinor/ecalc/commit/45affd6446a82b3852a55dd3a4def855b2c814f1))
* make references unique ([5bd0ad3](https://github.com/equinor/ecalc/commit/5bd0ad31a79a84dc7ad8e1bf7cb1eb7fceacec28))


### Bug Fixes {/* #bug-fixes-20 */}

* compressor model error messages ([f2acf84](https://github.com/equinor/ecalc/commit/f2acf84af6563fa43a3f06ecc64ccaa42126fc0f))
* do not allow consumers with identical names within same system ([#1118](https://github.com/equinor/ecalc/issues/1118)) ([504b923](https://github.com/equinor/ecalc/commit/504b9235cdee7063f452737460a446ae9dbdab9e))
* remove old charts when validating json results ([b3e6662](https://github.com/equinor/ecalc/commit/b3e6662bcb3e28274a2d7d25d140af0f08ab71f0))


### Miscellaneous Chores {/* #miscellaneous-chores-25 */}

* upgrade dependencies for week 38. Auto-generated by devCalc ([#1124](https://github.com/equinor/ecalc/issues/1124)) ([437cd57](https://github.com/equinor/ecalc/commit/437cd57f0081aab9b754015f11db15085be8ccfc))


### Code Refactoring {/* #code-refactoring-20 */}

* merge single and variable speed charts into one single chart ([#1134](https://github.com/equinor/ecalc/issues/1134)) ([b3e6662](https://github.com/equinor/ecalc/commit/b3e6662bcb3e28274a2d7d25d140af0f08ab71f0))
* merge single and variable speed pumps into one pump model ([b3e6662](https://github.com/equinor/ecalc/commit/b3e6662bcb3e28274a2d7d25d140af0f08ab71f0))
* move generator set model mapping ([5e6848a](https://github.com/equinor/ecalc/commit/5e6848a5683dc37711cffcb6ab6a911c843add91))
* move pump model mapping ([8aa0b33](https://github.com/equinor/ecalc/commit/8aa0b3399d46943daa79fe1df5cb54d29baf6333))
* move tabulated model mapping ([cd26814](https://github.com/equinor/ecalc/commit/cd26814ad8072a66f5eb11ef06331a5c0bd965ed))
* parse and validate compressor models when used ([75808a2](https://github.com/equinor/ecalc/commit/75808a2eb8606177e91507c4688a5de441612b83))
* remove compressor sampled dto ([64ca689](https://github.com/equinor/ecalc/commit/64ca6894747bb76cb449e4383df18ded2737b594))
* remove compressor stage dto ([#1133](https://github.com/equinor/ecalc/issues/1133)) ([3dbd515](https://github.com/equinor/ecalc/commit/3dbd515ca0b3835e2da535834a16f508c251426c))
* remove final dto multiple streams and pressures train ([#1128](https://github.com/equinor/ecalc/issues/1128)) ([88fb08f](https://github.com/equinor/ecalc/commit/88fb08f2c1263abc86ec6cd5bf56aa87d27e2f24))
* remove final dto simplified train ([#1125](https://github.com/equinor/ecalc/issues/1125)) ([565203a](https://github.com/equinor/ecalc/commit/565203a38b0e95d8aaf654c166a1c642480b15f5))
* remove final dto single speed compressor train ([#1123](https://github.com/equinor/ecalc/issues/1123)) ([b8a2196](https://github.com/equinor/ecalc/commit/b8a21965a8b725bc14c3816aea3a9650f492d31e))
* remove final dto variable speed train ([#1127](https://github.com/equinor/ecalc/issues/1127)) ([6379f24](https://github.com/equinor/ecalc/commit/6379f242b5d3291a155a7c60473429f7092e41d3))
* remove PathID ([63f2d84](https://github.com/equinor/ecalc/commit/63f2d84b321ecb786fed2bf06af0fced9b196987))
* remove unused classes ([3939a5d](https://github.com/equinor/ecalc/commit/3939a5dde22227c2d24e625d466188e2dd2a8c20))
* use common mapper class ([dbc63df](https://github.com/equinor/ecalc/commit/dbc63dfb5f16465a2cd600e1328b9bbf8c5c1a75))

## [10.0.23](https://github.com/equinor/ecalc/compare/v10.0.22...v10.0.23) (2025-09-11) {/* #10023-2025-09-11 */}


### Bug Fixes {/* #bug-fixes-21 */}

* don't crash when temporal model has been adjusted ([01276f5](https://github.com/equinor/ecalc/commit/01276f5b0b0f3558a9d7f02c93db8b00a6c25268))
* only validate pressures when rates and regularity are positive ([#1112](https://github.com/equinor/ecalc/issues/1112)) ([820c257](https://github.com/equinor/ecalc/commit/820c2572b946b99b69e1ebf64ed641f2b9c4ca84))


### Miscellaneous Chores {/* #miscellaneous-chores-26 */}

* allow pressure input values to be zero ([#1111](https://github.com/equinor/ecalc/issues/1111)) ([b26fa7f](https://github.com/equinor/ecalc/commit/b26fa7f414d52562cd5088d9df39e98eae667574))
* **deps:** bump actions/setup-node from 4 to 5 ([aae9e7f](https://github.com/equinor/ecalc/commit/aae9e7fbb8cde3cadc1425d22bc79f65aa25c760))


### Code Refactoring {/* #code-refactoring-21 */}

* map all models in a single mapper ([5398b23](https://github.com/equinor/ecalc/commit/5398b231e64fc8a3ad77b01ca058898c56161c66))
* remove dto from compressor sampled ([#1113](https://github.com/equinor/ecalc/issues/1113)) ([e749e1c](https://github.com/equinor/ecalc/commit/e749e1c5e44bf0cc53f7c3073fc26eb839480653))
* remove dto from compressor train multiple streams and pressures ([#1110](https://github.com/equinor/ecalc/issues/1110)) ([d1a43bb](https://github.com/equinor/ecalc/commit/d1a43bba573aaa3d3434c7c30339fb23cc42b598))

## [10.0.22](https://github.com/equinor/ecalc/compare/v10.0.21...v10.0.22) (2025-09-09) {/* #10022-2025-09-09 */}


### Bug Fixes {/* #bug-fixes-22 */}

* validation/parsing of data with operational_settings_results ([d329c41](https://github.com/equinor/ecalc/commit/d329c4164224f8f2baa637a78512e6c4f0322adf))


### Performance Improvements {/* #performance-improvements */}

* move validation of pressure ratios to before calculations ([b007259](https://github.com/equinor/ecalc/commit/b007259955504e05d60874590a6dae23013d4b79))
* move validation of pressure values to before calculations ([#1090](https://github.com/equinor/ecalc/issues/1090)) ([b007259](https://github.com/equinor/ecalc/commit/b007259955504e05d60874590a6dae23013d4b79))
* move validation of rate values to before calculations ([b007259](https://github.com/equinor/ecalc/commit/b007259955504e05d60874590a6dae23013d4b79))

## [10.0.21](https://github.com/equinor/ecalc/compare/v10.0.20...v10.0.21) (2025-09-08) {/* #10021-2025-09-08 */}


### Bug Fixes {/* #bug-fixes-23 */}

* do not allow empty load or fuel rate for direct consumer ([#1095](https://github.com/equinor/ecalc/issues/1095)) ([794005e](https://github.com/equinor/ecalc/commit/794005e8024c6d8f42989e6d74934c1bd163df18))
* enable compressors on both sides of interstage pressure to recirculate to find solution ([#1093](https://github.com/equinor/ecalc/issues/1093)) ([91ebb2c](https://github.com/equinor/ecalc/commit/91ebb2c4e29fcd033ecbdb732f5d79bf57a6c97f))
* ensure float comparsion is ok ([#1102](https://github.com/equinor/ecalc/issues/1102)) ([b177035](https://github.com/equinor/ecalc/commit/b17703529375cd529dddc41a0c608535fc6fbb0c))
* ensure that ecalc works with numpy1 ([e6545de](https://github.com/equinor/ecalc/commit/e6545def1056512e8e0757e6c46180db31f4fea8))
* remove result from consumer system ([11bbc1f](https://github.com/equinor/ecalc/commit/11bbc1f7bc6251cc4eabd0271277d9cb9f62a861))


### Miscellaneous Chores {/* #miscellaneous-chores-27 */}

* **deps:** bump actions/checkout from 4 to 5 ([e9936ae](https://github.com/equinor/ecalc/commit/e9936aefbd1afef8a6b21cbb280141e9861a4490))
* remove list of expression from TimeSeriesExpression ([#1094](https://github.com/equinor/ecalc/issues/1094)) ([af8e508](https://github.com/equinor/ecalc/commit/af8e5088ee5a6e1b9e3ac7fbb3039fd030259047))
* upgrade dependencies for week 36. Auto-generated by devCalc ([#1092](https://github.com/equinor/ecalc/issues/1092)) ([c653abb](https://github.com/equinor/ecalc/commit/c653abb567b5f6fdde5147d195beb183c3df2973))


### Code Refactoring {/* #code-refactoring-22 */}

* move model parsing inside reference service ([1f1eb21](https://github.com/equinor/ecalc/commit/1f1eb21dbac207e14e28dd9d9d6d29da29a62061))
* remove class variables ([c4d795b](https://github.com/equinor/ecalc/commit/c4d795bdb5a956bdb6df67f94d1dbce93b1fb168))
* remove dto dependency from compressor train model ([#1088](https://github.com/equinor/ecalc/issues/1088)) ([25eb245](https://github.com/equinor/ecalc/commit/25eb24576e65ef5c3c0469221a131aac68a0fad6))
* remove dto from simplified train with known stages ([#1091](https://github.com/equinor/ecalc/issues/1091)) ([5e9d49f](https://github.com/equinor/ecalc/commit/5e9d49ff1c5932fedd77594039b32903853d9502))
* remove dto from simplified train with unknown stages ([#1096](https://github.com/equinor/ecalc/issues/1096)) ([72b5f07](https://github.com/equinor/ecalc/commit/72b5f0746060936c89fb678dc850f0b811f258ba))
* remove dto from single speed compressor train ([#1099](https://github.com/equinor/ecalc/issues/1099)) ([3eaf142](https://github.com/equinor/ecalc/commit/3eaf142bc0ed8839f1b253734c33b3fc6f7012ba))
* remove dto from variable speed train ([#1101](https://github.com/equinor/ecalc/issues/1101)) ([da827d4](https://github.com/equinor/ecalc/commit/da827d4fde523b51beee864ad03d55a5dd13cfa6))
* simplify validation exceptions ([f257cd1](https://github.com/equinor/ecalc/commit/f257cd1c49678266cf3e20bfc748228969dc1854))
* validate input before evaluating compressor model ([f0942aa](https://github.com/equinor/ecalc/commit/f0942aaeda327ef9d96b3defb01857989aeafbf2))


### Continuous Integration {/* #continuous-integration-6 */}

* fix pipeline ([f9e7891](https://github.com/equinor/ecalc/commit/f9e7891d6906f11caf02231783d74e98f6f7b85d))
* remove non-working deps freezing workflow ([#1085](https://github.com/equinor/ecalc/issues/1085)) ([2ada71f](https://github.com/equinor/ecalc/commit/2ada71f198407dafb6e81f57a41a3e97fb12c5ca))
* workflow for freezing reqs to seperate branch ([#1079](https://github.com/equinor/ecalc/issues/1079)) ([9e022cd](https://github.com/equinor/ecalc/commit/9e022cd24ac3698a40bbe2ce5270c277936dd38b))

## [10.0.20](https://github.com/equinor/ecalc/compare/v10.0.19...v10.0.20) (2025-09-01) {/* #10020-2025-09-01 */}


### Continuous Integration {/* #continuous-integration-7 */}

* make release please correctly update uv.lock on new version ([#1080](https://github.com/equinor/ecalc/issues/1080)) ([27b5be3](https://github.com/equinor/ecalc/commit/27b5be37e4479bb17c52f48173bfc5f6743e8756))
* update uv.lock ([#1081](https://github.com/equinor/ecalc/issues/1081)) ([43e9842](https://github.com/equinor/ecalc/commit/43e98426e5dfb465f79a94514514e2f6ccb96577))

## [10.0.19](https://github.com/equinor/ecalc/compare/v10.0.18...v10.0.19) (2025-09-01) {/* #10019-2025-09-01 */}


### Bug Fixes {/* #bug-fixes-24 */}

* fix build of ecalc with uv/hatchling ([266f8c9](https://github.com/equinor/ecalc/commit/266f8c9db4ae4c93af7e8e364a74e08b1bd396f6))
* map downstream pressure control from yaml to domain ([#1073](https://github.com/equinor/ecalc/issues/1073)) ([ce67712](https://github.com/equinor/ecalc/commit/ce67712446d0d4c52658b26fdec51df14207feef))
* pre-commit skip no-commit-to-branch in ci ([#1071](https://github.com/equinor/ecalc/issues/1071)) ([de31554](https://github.com/equinor/ecalc/commit/de3155458b55c54629cd16da7ef2ef162a5da83f))
* uv lock ([#1070](https://github.com/equinor/ecalc/issues/1070)) ([75e22d9](https://github.com/equinor/ecalc/commit/75e22d9ec110c16ad5230221003eb83d1286ff1b))


### Miscellaneous Chores {/* #miscellaneous-chores-28 */}

* bump NeqSim version to 3.0.38 ([#1058](https://github.com/equinor/ecalc/issues/1058)) ([c2ac17d](https://github.com/equinor/ecalc/commit/c2ac17dac0d61fd609e38bc2eb9121872fb124f4))
* uv as package manager ([#926](https://github.com/equinor/ecalc/issues/926)) ([a692815](https://github.com/equinor/ecalc/commit/a692815ebb2eb7578f56a53bc60d3a117d0ff533))


### Code Refactoring {/* #code-refactoring-23 */}

* remove double mapping pump model ([#1066](https://github.com/equinor/ecalc/issues/1066)) ([f0f5115](https://github.com/equinor/ecalc/commit/f0f511543301da8119106141a979f5d5b5c5e940))
* simplify consumer function mapping ([261fa48](https://github.com/equinor/ecalc/commit/261fa48b9073b6c85ed96eedbc0a73770cc22666))
* simplify consumer system with domain time series objects ([#1063](https://github.com/equinor/ecalc/issues/1063)) ([d6f019b](https://github.com/equinor/ecalc/commit/d6f019b82f8d43ed67b7b9dd1f7368fc809c52b0))


### Tests {/* #tests-6 */}

* add CABLE_LOSS to power from shore event ([d75f05b](https://github.com/equinor/ecalc/commit/d75f05b7a532312570b747c4b371ba3a8d374f8f))

## [10.0.18](https://github.com/equinor/ecalc/compare/v10.0.17...v10.0.18) (2025-08-25) {/* #10018-2025-08-25 */}


### Miscellaneous Chores {/* #miscellaneous-chores-29 */}

* upgrade dependencies for week 35. Auto-generated by devCalc ([#1061](https://github.com/equinor/ecalc/issues/1061)) ([1fba1cd](https://github.com/equinor/ecalc/commit/1fba1cddf0ffec8ffb415391520de57f480cdf93))

## [10.0.17](https://github.com/equinor/ecalc/compare/v10.0.16...v10.0.17) (2025-08-25) {/* #10017-2025-08-25 */}


### Bug Fixes {/* #bug-fixes-25 */}

* some models crashes with monthly frequency ([#1059](https://github.com/equinor/ecalc/issues/1059)) ([a46a250](https://github.com/equinor/ecalc/commit/a46a250ae119a5af81dd5336ad4a2cbad8aa7b7c))

## [10.0.16](https://github.com/equinor/ecalc/compare/v10.0.15...v10.0.16) (2025-08-22) {/* #10016-2025-08-22 */}


### Bug Fixes {/* #bug-fixes-26 */}

* handle inaccuracy in neqsim handling of standard rate calculation ([#1057](https://github.com/equinor/ecalc/issues/1057)) ([df83293](https://github.com/equinor/ecalc/commit/df832936a3784f84572117f3cee8ceabb16f22c6))


### Miscellaneous Chores {/* #miscellaneous-chores-30 */}

* update docs ([b8bd2e6](https://github.com/equinor/ecalc/commit/b8bd2e6128f6025f616af16aed33c2ce9d13faf2))

## [10.0.15](https://github.com/equinor/ecalc/compare/v10.0.14...v10.0.15) (2025-08-21) {/* #10015-2025-08-21 */}


### Bug Fixes {/* #bug-fixes-27 */}

* filter consumers with no model for period ([4a34e41](https://github.com/equinor/ecalc/commit/4a34e410da2a1a43e13d787c673de02ddc4da5c0))
* make sure dimension of rate per stream is correct for models with only one date ([#1052](https://github.com/equinor/ecalc/issues/1052)) ([de882b6](https://github.com/equinor/ecalc/commit/de882b66551f8b872b2b2a1dbd5d61c7c285cfe3))
* which composition to use when there is zero rate passing through a compressor ([#1053](https://github.com/equinor/ecalc/issues/1053)) ([bec2a11](https://github.com/equinor/ecalc/commit/bec2a110b47067f55865def5553c108f9c8b9c06))


### Code Refactoring {/* #code-refactoring-24 */}

* unify tabular consumer time series interfaces ([#1041](https://github.com/equinor/ecalc/issues/1041)) ([bd79993](https://github.com/equinor/ecalc/commit/bd79993153b3e6fa0ed95caf077b9550cc6b0176))
* use time series mask for time series rate and power ([#1051](https://github.com/equinor/ecalc/issues/1051)) ([c5b39db](https://github.com/equinor/ecalc/commit/c5b39dbebc1b15c767a09b1fade8dd90d8685918))

## [10.0.14](https://github.com/equinor/ecalc/compare/v10.0.13...v10.0.14) (2025-08-19) {/* #10014-2025-08-19 */}


### Miscellaneous Chores {/* #miscellaneous-chores-31 */}

* upgrade dependencies for week 34. Auto-generated by devCalc ([#1048](https://github.com/equinor/ecalc/issues/1048)) ([200f5a1](https://github.com/equinor/ecalc/commit/200f5a12f32c8f991b958372d6d666db37861780))


### Code Refactoring {/* #code-refactoring-25 */}

* direct consumer function time series power loss factor ([#1040](https://github.com/equinor/ecalc/issues/1040)) ([5451eed](https://github.com/equinor/ecalc/commit/5451eedb80b0dbdba2c37f9d5c1566e4561f4151))
* introduce time series power loss factor ([#1012](https://github.com/equinor/ecalc/issues/1012)) ([c998adb](https://github.com/equinor/ecalc/commit/c998adb22a25f9484e2c1e483e3e728630cdaf57))
* use time series flow rate for direct consumer function ([#1013](https://github.com/equinor/ecalc/issues/1013)) ([457b63f](https://github.com/equinor/ecalc/commit/457b63fdb877c5b91143b064210df186e775534b))
* use TimeSeries interfaces for CompressorConsumerFunction ([0d79cfe](https://github.com/equinor/ecalc/commit/0d79cfeb0ebbc3822d64c8827ff21f262a40aa93))

## [10.0.13](https://github.com/equinor/ecalc/compare/v10.0.12...v10.0.13) (2025-08-13) {/* #10013-2025-08-13 */}


### Bug Fixes {/* #bug-fixes-28 */}

* control margin error message ([47a9ac2](https://github.com/equinor/ecalc/commit/47a9ac2b046bbab615a575d190ca26a56fc39474))
* improve validation errors for expressions ([4fbec7f](https://github.com/equinor/ecalc/commit/4fbec7f9a82198225382af3b2c801b1e00c661d9))
* invalid chart validation error ([52c71f0](https://github.com/equinor/ecalc/commit/52c71f078434d41f0f2689934f0e00f05f6fd49a))


### Miscellaneous Chores {/* #miscellaneous-chores-32 */}

* **deps:** bump actions/checkout from 4 to 5 ([eefc8cd](https://github.com/equinor/ecalc/commit/eefc8cd5a13f3e0799d89a9dea2a88ef4cc3622c))
* **deps:** bump actions/download-artifact from 4 to 5 ([1aa0793](https://github.com/equinor/ecalc/commit/1aa0793469ce6d8c73aca6f0e71ee3e44e3e3ea4))


### Code Refactoring {/* #code-refactoring-26 */}

* use new fluidstream object in compressor models and results ([#1006](https://github.com/equinor/ecalc/issues/1006)) ([14f1ce0](https://github.com/equinor/ecalc/commit/14f1ce0bd2a081be19fb0136178849593262adcb))


### Continuous Integration {/* #continuous-integration-8 */}

* set up default dependabot alerts for all package systems ([bfd3d2b](https://github.com/equinor/ecalc/commit/bfd3d2bdcb51bf631430a60fbca576b7c14818c7))

## [10.0.12](https://github.com/equinor/ecalc/compare/v10.0.11...v10.0.12) (2025-08-05) {/* #10012-2025-08-05 */}


### Miscellaneous Chores {/* #miscellaneous-chores-33 */}

* allow versionstrings with v prefix to be treated as version ([d52a314](https://github.com/equinor/ecalc/commit/d52a314c697979b84017eb11f98b90bb00943aab))
* upgrade dependencies for week 31. Auto-generated by devCalc ([31096ec](https://github.com/equinor/ecalc/commit/31096ecc91194a83ccb6db47ac7e7911d254872c))
* upgrade dependencies for week 32. Auto-generated by devCalc ([3d2f38c](https://github.com/equinor/ecalc/commit/3d2f38c1991d06815085ea5e98fffb5790d8f925))

## [10.0.11](https://github.com/equinor/ecalc/compare/v10.0.10...v10.0.11) (2025-07-23) {/* #10011-2025-07-23 */}


### Continuous Integration {/* #continuous-integration-9 */}

* needs attribute required to read output ([28f8c35](https://github.com/equinor/ecalc/commit/28f8c3578197903d91d8181a75acdafa8fa1494c))

## [10.0.10](https://github.com/equinor/ecalc/compare/v10.0.9...v10.0.10) (2025-07-23) {/* #10010-2025-07-23 */}


### Miscellaneous Chores {/* #miscellaneous-chores-34 */}

* fix workflow name ([96f644b](https://github.com/equinor/ecalc/commit/96f644b1756ba2f69a0925791b6bd52c00560736))


### Continuous Integration {/* #continuous-integration-10 */}

* fix if statement, as any non true value means false ([aacd035](https://github.com/equinor/ecalc/commit/aacd0351914e5527e14695bc79942beb26fe2571))
* trigger publish via on_workflow_run event ([e6dad6e](https://github.com/equinor/ecalc/commit/e6dad6e97628babe086cd83c3b0a6f4dc2a47bfa))
* use ul and dl artifacts to exchange data betw workflows ([34f4ddc](https://github.com/equinor/ecalc/commit/34f4ddcdea637f3a9d15ef967472d5a373f4f13e))

## [10.0.9](https://github.com/equinor/ecalc/compare/v10.0.8...v10.0.9) (2025-07-22) {/* #1009-2025-07-22 */}


### Continuous Integration {/* #continuous-integration-11 */}

* use relative path for calling action ([0326512](https://github.com/equinor/ecalc/commit/032651251fb2d1b5648fc5e6787c5a33722b346b))

## [10.0.8](https://github.com/equinor/ecalc/compare/v10.0.7...v10.0.8) (2025-07-22) {/* #1008-2025-07-22 */}


### Continuous Integration {/* #continuous-integration-12 */}

* trigger publish based on another workflow completion ([311a18c](https://github.com/equinor/ecalc/commit/311a18c0a0be8fa01c91f9d4688dba58af29b2a2))

## [10.0.7](https://github.com/equinor/ecalc/compare/v10.0.6...v10.0.7) (2025-07-22) {/* #1007-2025-07-22 */}


### Continuous Integration {/* #continuous-integration-13 */}

* make publish event driven to allow for trusted publishing ([7938ea0](https://github.com/equinor/ecalc/commit/7938ea00611db9b844fc6a7667b239c03c72affd))

## [10.0.6](https://github.com/equinor/ecalc/compare/v10.0.5...v10.0.6) (2025-07-22) {/* #1006-2025-07-22 */}


### Miscellaneous Chores {/* #miscellaneous-chores-35 */}

* upgrade dependencies for week 29. Auto-generated by devCalc ([76adb32](https://github.com/equinor/ecalc/commit/76adb32292b8533de92e242ae70c1b794e74771c))


### Code Refactoring {/* #code-refactoring-27 */}

* introduce time series pressure ([#1009](https://github.com/equinor/ecalc/issues/1009)) ([8c52f7f](https://github.com/equinor/ecalc/commit/8c52f7faf03a75f6681f29820ccd55e94f410add))

## [10.0.5](https://github.com/equinor/ecalc/compare/v10.0.4...v10.0.5) (2025-07-11) {/* #1005-2025-07-11 */}


### Miscellaneous Chores {/* #miscellaneous-chores-36 */}

* don't ignore missing imports mypy ([#996](https://github.com/equinor/ecalc/issues/996)) ([f88d163](https://github.com/equinor/ecalc/commit/f88d163f676cc5e1442e85521f026e26e32c3e3c))
* remove type ignore ([#998](https://github.com/equinor/ecalc/issues/998)) ([eb6fbe2](https://github.com/equinor/ecalc/commit/eb6fbe24dc099be7e1cfd0dc815a242c5043bae2))


### Code Refactoring {/* #code-refactoring-28 */}

* Introduce TimeSeriesExpression and ExpressionTimeSeriesFlowRate ([#1008](https://github.com/equinor/ecalc/issues/1008)) ([4a429bd](https://github.com/equinor/ecalc/commit/4a429bdff23add6b27884a4e92376b01e34a5039))
* remove category from components ([feb0707](https://github.com/equinor/ecalc/commit/feb0707b7c862da8147a88d094fcb0d651950c90))
* separate category from EnergyComponent ([99700cb](https://github.com/equinor/ecalc/commit/99700cbd17aed9f27fcbb6e851116e54b958697c))
* track yaml hierarchy context and info in YamlModel ([#1005](https://github.com/equinor/ecalc/issues/1005)) ([443851e](https://github.com/equinor/ecalc/commit/443851e9a8ef5aa694c92a5cc8fb201ceaa74038))

## [10.0.4](https://github.com/equinor/ecalc/compare/v10.0.3...v10.0.4) (2025-07-03) {/* #1004-2025-07-03 */}


### Bug Fixes {/* #bug-fixes-29 */}

* array to list return list if 0D arrays ([#1001](https://github.com/equinor/ecalc/issues/1001)) ([8a8dac8](https://github.com/equinor/ecalc/commit/8a8dac83223582bb7bc924cd49341b40ff43d48d))


### Miscellaneous Chores {/* #miscellaneous-chores-37 */}

* upgrade dependencies for week 27. Auto-generated by devCalc ([8ea63c2](https://github.com/equinor/ecalc/commit/8ea63c2a26fe161c91253dc9b6fbbcb88de8ac07))

## [10.0.3](https://github.com/equinor/ecalc/compare/v10.0.2...v10.0.3) (2025-07-02) {/* #1003-2025-07-02 */}


### Bug Fixes {/* #bug-fixes-30 */}

* FileContext.start might be None ([471f0af](https://github.com/equinor/ecalc/commit/471f0af52d460420247ab601ce6b8d0eb72c0c59))


### Documentation {/* #documentation-9 */}

* add migration guide for breaking change to required END ([4867c2c](https://github.com/equinor/ecalc/commit/4867c2c0aeea9738845ef2fb60225a8343a1d8f5))
* fix slug ([540e1ba](https://github.com/equinor/ecalc/commit/540e1ba1eb99d8cd04f60d26074276d057848098))
* make it clear how start and end works, with good examples ([3e31c49](https://github.com/equinor/ecalc/commit/3e31c499b71095bf853c065803d2380ef81f15d9))
* update changelog v10 ([06e8999](https://github.com/equinor/ecalc/commit/06e899963c4ca4f888ff177341fb5b644cc40130))

## [10.0.2](https://github.com/equinor/ecalc/compare/v10.0.1...v10.0.2) (2025-06-30) {/* #1002-2025-06-30 */}


### Bug Fixes {/* #bug-fixes-31 */}

* issue with single string value in resource ([21863df](https://github.com/equinor/ecalc/commit/21863df6587352ad69e3ead5fc8c6339a5f24c42))

## [10.0.1](https://github.com/equinor/ecalc/compare/v10.0.0...v10.0.1) (2025-06-30) {/* #1001-2025-06-30 */}


### Bug Fixes {/* #bug-fixes-32 */}

* FileContext for resource errors used index ([225542a](https://github.com/equinor/ecalc/commit/225542ab189b8abe84d7ca71b5fc024bba4c5b80))
* missing file context for InvalidResourceException ([2723204](https://github.com/equinor/ecalc/commit/272320481bc5f149b685e06fd673351dc2eabac6))


### Code Refactoring {/* #code-refactoring-29 */}

* tabular consumer function part 5 ([#984](https://github.com/equinor/ecalc/issues/984)) ([99c5c5e](https://github.com/equinor/ecalc/commit/99c5c5ebaa15310338d15b0bf3fe3c2cdab16a3c))

## [10.0.0](https://github.com/equinor/ecalc/compare/v9.18.1...v10.0.0) (2025-06-27) {/* #1000-2025-06-27 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-3 */}

* The END keyword is now a required keyword in the yaml model file

### Bug Fixes {/* #bug-fixes-33 */}

* actually use the upper and lower bound provided for finding the shaft speed of a compressor train ([#963](https://github.com/equinor/ecalc/issues/963)) ([5781479](https://github.com/equinor/ecalc/commit/578147956fdbc3fcbfea74bbbf22b332bd25880f))
* bug in validation when a file reference didn't exist ([995abbd](https://github.com/equinor/ecalc/commit/995abbd8454803f91bc2e0ca150045180816f42d))
* include file context for yaml validation errors ([78f1508](https://github.com/equinor/ecalc/commit/78f15086669f647578d1fa19f3283e7f408cd508))
* provide FileContext in validation errors ([#967](https://github.com/equinor/ecalc/issues/967)) ([9557d2f](https://github.com/equinor/ecalc/commit/9557d2f2a5c4fbde862c9d6675711a713d317f86))
* provide resource validation errors in model validation ([#973](https://github.com/equinor/ecalc/issues/973)) ([8cba8c8](https://github.com/equinor/ecalc/commit/8cba8c81a4682d99714cc62a91f7683be2e816fc))
* resource validation in YamlModel ([#977](https://github.com/equinor/ecalc/issues/977)) ([3d0876c](https://github.com/equinor/ecalc/commit/3d0876c4525a290c91338d1c1a9630f0bda9ef26))
* set unit for turbine loads to mw in results ([#975](https://github.com/equinor/ecalc/issues/975)) ([55c67f9](https://github.com/equinor/ecalc/commit/55c67f934a4117410e6b53b8fa6aef7a45669384))


### Documentation {/* #documentation-10 */}

* update documentation about the END keyword ([32e79e1](https://github.com/equinor/ecalc/commit/32e79e1ee0abe42c86c06ef1bb682966750c9914))


### Miscellaneous Chores {/* #miscellaneous-chores-38 */}

* fix faulty loop causing index out of range ([#971](https://github.com/equinor/ecalc/issues/971)) ([d4a2fb8](https://github.com/equinor/ecalc/commit/d4a2fb81db664735dede174bd4c03f29f752c87a))
* update test snapshots ([55c67f9](https://github.com/equinor/ecalc/commit/55c67f934a4117410e6b53b8fa6aef7a45669384))
* upgrade dependencies for week 26. Auto-generated by devCalc ([#976](https://github.com/equinor/ecalc/issues/976)) ([5b2f290](https://github.com/equinor/ecalc/commit/5b2f290b1565ba6137345e8c31d5f707701c0264))


### Code Refactoring {/* #code-refactoring-30 */}

* move fluid_stream and refactor tests ([#969](https://github.com/equinor/ecalc/issues/969)) ([715e557](https://github.com/equinor/ecalc/commit/715e557a238a3706d0d6c07328a0bf8d5eb8d026))
* move methods out of tabular energy function ([#981](https://github.com/equinor/ecalc/issues/981)) ([28a4d22](https://github.com/equinor/ecalc/commit/28a4d224c2284ec51b06180914a88a1ea385f08e))
* move setup interpolator to common ([011d23e](https://github.com/equinor/ecalc/commit/011d23e73d5b27acf342c3551082de38b5fcc6d6))
* move turbine model to infrastructure and remove dto ([#966](https://github.com/equinor/ecalc/issues/966)) ([4c23326](https://github.com/equinor/ecalc/commit/4c2332658592ce3af772f32e26414134c6244243))
* remove CompressorSystemConsumerFunction dto ([#964](https://github.com/equinor/ecalc/issues/964)) ([fec60bc](https://github.com/equinor/ecalc/commit/fec60bc278e1bb2366dac9f73367db4065746fbf))
* remove dto.CompressorConsumerFunction ([#961](https://github.com/equinor/ecalc/issues/961)) ([2389c0f](https://github.com/equinor/ecalc/commit/2389c0f0d1feaeb5f87f11d2574052a92d6cd9ad))
* remove dto.PumpConsumerFunction ([#960](https://github.com/equinor/ecalc/issues/960)) ([87bc6a9](https://github.com/equinor/ecalc/commit/87bc6a9096b6d37f497a7c0e6ce4f6d05c20c08e))
* remove output frequency from global time vector and make END a required keyword in yaml ([#936](https://github.com/equinor/ecalc/issues/936)) ([32e79e1](https://github.com/equinor/ecalc/commit/32e79e1ee0abe42c86c06ef1bb682966750c9914))
* remove PumpSystemConsumerFunction dto ([#965](https://github.com/equinor/ecalc/issues/965)) ([9a1a95b](https://github.com/equinor/ecalc/commit/9a1a95bb7d9ae4bf32979e2b2efc190a4d0f20f2))
* split function setup into separate method ([daa73be](https://github.com/equinor/ecalc/commit/daa73be8799c5cfd7338ed592f0971678853810f))
* split interpolator ([a9baff1](https://github.com/equinor/ecalc/commit/a9baff1fa647b72b9f3a0514652d831e0809273e))
* tabular consumer function part 1 ([#979](https://github.com/equinor/ecalc/issues/979)) ([b798962](https://github.com/equinor/ecalc/commit/b79896258857d14bc00d56b8008494c1e60d08e6))
* tabular consumer function part 2 ([#980](https://github.com/equinor/ecalc/issues/980)) ([6d2af54](https://github.com/equinor/ecalc/commit/6d2af54752666d7c7e07cc22e04c5329bcdd8e20))


### Tests {/* #tests-7 */}

* updated tests and snapshots to reflect changes ([32e79e1](https://github.com/equinor/ecalc/commit/32e79e1ee0abe42c86c06ef1bb682966750c9914))

## [9.18.1](https://github.com/equinor/ecalc/compare/v9.18.0...v9.18.1) (2025-06-19) {/* #9181-2025-06-19 */}


### Bug Fixes {/* #bug-fixes-34 */}

* copy stream instead of reference to stream when splitting into subtrains ([#955](https://github.com/equinor/ecalc/issues/955)) ([8d46078](https://github.com/equinor/ecalc/commit/8d46078ee38d3c126b958d0e87e8c17cce8a260c))


### Miscellaneous Chores {/* #miscellaneous-chores-39 */}

* update changelog ([8d46078](https://github.com/equinor/ecalc/commit/8d46078ee38d3c126b958d0e87e8c17cce8a260c))


### Code Refactoring {/* #code-refactoring-31 */}

* remove dto.TabulatedConsumerFunction ([#946](https://github.com/equinor/ecalc/issues/946)) ([07e87fb](https://github.com/equinor/ecalc/commit/07e87fb1359312811090b69601d554d07b55aba7))

## [9.18.0](https://github.com/equinor/ecalc/compare/v9.17.7...v9.18.0) (2025-06-19) {/* #9180-2025-06-19 */}


### Features {/* #features-9 */}

* provide co2 intensity results for cli ([#938](https://github.com/equinor/ecalc/issues/938)) ([5d462ae](https://github.com/equinor/ecalc/commit/5d462aece20dcfda9bf2acb4bd50df798b699f21))


### Bug Fixes {/* #bug-fixes-35 */}

* avoid using neqsim until evaluation ([#950](https://github.com/equinor/ecalc/issues/950)) ([59caa8c](https://github.com/equinor/ecalc/commit/59caa8ce1d4eaca37e006873cc3789e868079826))


### Documentation {/* #documentation-11 */}

* move CO2 intensity to 9.18 ([#951](https://github.com/equinor/ecalc/issues/951)) ([e86cd30](https://github.com/equinor/ecalc/commit/e86cd30ecacb00cdf4d8b6e733925059766aca41))
* update changelog and docs cli co2 intensity ([#945](https://github.com/equinor/ecalc/issues/945)) ([86a3754](https://github.com/equinor/ecalc/commit/86a3754d0ae0009ab00cd6dd7c42b5afda81c37e))


### Miscellaneous Chores {/* #miscellaneous-chores-40 */}

* move all rounding of results to the end ([#940](https://github.com/equinor/ecalc/issues/940)) ([af99ed5](https://github.com/equinor/ecalc/commit/af99ed59e50d9d4095cae77623b5862566f05e72))
* upgrade dependencies for week 25. Auto-generated by devCalc ([#949](https://github.com/equinor/ecalc/issues/949)) ([5c1c4a2](https://github.com/equinor/ecalc/commit/5c1c4a2dc26e1d5f001531590eb1b7650828e022))


### Code Refactoring {/* #code-refactoring-32 */}

* don't use dto.ConsumerFunciton in fuel/el-consumers ([#942](https://github.com/equinor/ecalc/issues/942)) ([b674534](https://github.com/equinor/ecalc/commit/b674534211f78c1d7989888e1c3443223fae52c4))
* remove dto.DirectConsumerFunction ([#944](https://github.com/equinor/ecalc/issues/944)) ([ed64989](https://github.com/equinor/ecalc/commit/ed64989a0daf882f0c3aa71c4dd705e418315931))

## [9.17.7](https://github.com/equinor/ecalc/compare/v9.17.6...v9.17.7) (2025-06-13) {/* #9177-2025-06-13 */}


### Documentation {/* #documentation-12 */}

* post release of libecalc v9.17.6 ([#922](https://github.com/equinor/ecalc/issues/922)) ([6b5e26e](https://github.com/equinor/ecalc/commit/6b5e26ed987c8291097673a8d78f13c7a71faadb))


### Miscellaneous Chores {/* #miscellaneous-chores-41 */}

* relax pandas constraint ([#925](https://github.com/equinor/ecalc/issues/925)) ([c17bcb2](https://github.com/equinor/ecalc/commit/c17bcb2bce84b327749b817bf4c839bf1cb721e9))
* upgrade dependencies for week 24. Auto-generated by devCalc ([38bcb34](https://github.com/equinor/ecalc/commit/38bcb345c9f4bf8f0906f847869b2240bf201b42))
* upgrade dependencies for week 24. Auto-generated by devCalc ([#929](https://github.com/equinor/ecalc/issues/929)) ([99906ab](https://github.com/equinor/ecalc/commit/99906ab70aaf43d00c7da15483a8acfc12bfc00b))


### Code Refactoring {/* #code-refactoring-33 */}

* don't expose dto and graph ([#939](https://github.com/equinor/ecalc/issues/939)) ([7ffbaa6](https://github.com/equinor/ecalc/commit/7ffbaa6e91583f9b44e1e2a855170a50fd6c671d))
* fluid subdomain - consolidate scattered code and ddd ([cf03bb9](https://github.com/equinor/ecalc/commit/cf03bb916c557860833cb88fb40be6fd5ef5c59b))
* move and rename process ddd ([#932](https://github.com/equinor/ecalc/issues/932)) ([ce4aa26](https://github.com/equinor/ecalc/commit/ce4aa2694ae0595733414c45652c82ad653f3767))
* remove EnergyCalculator ([afe0328](https://github.com/equinor/ecalc/commit/afe032855e1d6b3b190e88e9e55c19566ae6e7e9))
* remove pydantic from VariablesMap ([dfe466e](https://github.com/equinor/ecalc/commit/dfe466eeff7ffacc4f95b09915ab94e92fed0609))

## [9.17.6](https://github.com/equinor/ecalc/compare/v9.17.5...v9.17.6) (2025-06-05) {/* #9176-2025-06-05 */}


### Miscellaneous Chores {/* #miscellaneous-chores-42 */}

* upgrade dependencies for week 23. Auto-generated by devCalc ([#919](https://github.com/equinor/ecalc/issues/919)) ([7372b59](https://github.com/equinor/ecalc/commit/7372b59f33ae20479b10732e9a79d2dd12ee1b70))

## [9.17.5](https://github.com/equinor/ecalc/compare/v9.17.4...v9.17.5) (2025-06-05) {/* #9175-2025-06-05 */}


### Bug Fixes {/* #bug-fixes-36 */}

* repair broken get max standard rate code ([#914](https://github.com/equinor/ecalc/issues/914)) ([2e2d044](https://github.com/equinor/ecalc/commit/2e2d04457f80c02d5f7191f68430b60a6648c5c7))


### Miscellaneous Chores {/* #miscellaneous-chores-43 */}

* add src to mypy path and fix or ignore al mypy errors ([#597](https://github.com/equinor/ecalc/issues/597)) ([287d405](https://github.com/equinor/ecalc/commit/287d40508f7337ad7a98294eed14da850035ba2d))
* upgrade dependencies for week 23. Auto-generated by devCalc ([#917](https://github.com/equinor/ecalc/issues/917)) ([49e6e96](https://github.com/equinor/ecalc/commit/49e6e9653b130ae6acf6c583aa877c8431adbd34))

## [9.17.4](https://github.com/equinor/ecalc/compare/v9.17.3...v9.17.4) (2025-06-03) {/* #9174-2025-06-03 */}


### Miscellaneous Chores {/* #miscellaneous-chores-44 */}

* upgrade dependencies for week 23. Auto-generated by devCalc ([#915](https://github.com/equinor/ecalc/issues/915)) ([7c1c990](https://github.com/equinor/ecalc/commit/7c1c990504a5b34eb955a40b91f05a0ccf8d5520))

## [9.17.3](https://github.com/equinor/ecalc/compare/v9.17.2...v9.17.3) (2025-06-02) {/* #9173-2025-06-02 */}


### Miscellaneous Chores {/* #miscellaneous-chores-45 */}

* upgrade dependencies for week 23. Auto-generated by devCalc ([#911](https://github.com/equinor/ecalc/issues/911)) ([0d29e1d](https://github.com/equinor/ecalc/commit/0d29e1d6524439062f925a0b47857f5c3ac1d667))

## [9.17.2](https://github.com/equinor/ecalc/compare/v9.17.1...v9.17.2) (2025-05-28) {/* #9172-2025-05-28 */}


### Miscellaneous Chores {/* #miscellaneous-chores-46 */}

* format notebooks ([153b7e7](https://github.com/equinor/ecalc/commit/153b7e78e9adfad9b24447611212b2f1d27bcb92))
* remove unused code and improve docstrings ([#910](https://github.com/equinor/ecalc/issues/910)) ([3b58de0](https://github.com/equinor/ecalc/commit/3b58de0ea5e288a9aa0b5ff5f68c702e6e282139))
* update dependencies ([d9ef5d0](https://github.com/equinor/ecalc/commit/d9ef5d027ed77137cb0e2a946b6a3d8675e892b3))


### Code Refactoring {/* #code-refactoring-34 */}

* add CompressorTrainEvaluationInput and implement usage in all compressor trains ([#893](https://github.com/equinor/ecalc/issues/893)) ([ecb2b63](https://github.com/equinor/ecalc/commit/ecb2b633663b9109ccca08548c83f9f1695ae1d2))
* pass configuration directly to YamlModel ([dc47166](https://github.com/equinor/ecalc/commit/dc471663492485f3c9a50ed39d97faa317a761c9))
* remove unused EnergyCalculatorResult ([4be6382](https://github.com/equinor/ecalc/commit/4be63826a664e05bca696ef18d238321949e6a1c))
* use CompressorTrainEvaluationInput in compressor trains ([ecb2b63](https://github.com/equinor/ecalc/commit/ecb2b633663b9109ccca08548c83f9f1695ae1d2))


### Tests {/* #tests-8 */}

* remove redundant test for operational settings used ([#908](https://github.com/equinor/ecalc/issues/908)) ([f0d21dc](https://github.com/equinor/ecalc/commit/f0d21dc114249f72d9d9ee1e369c9348d2da1f6f))

## [9.17.1](https://github.com/equinor/ecalc/compare/v9.17.0...v9.17.1) (2025-05-26) {/* #9171-2025-05-26 */}


### Code Refactoring {/* #code-refactoring-35 */}

* use protocol for Rate and Pressure ([3e4cf0f](https://github.com/equinor/ecalc/commit/3e4cf0f178632f6a268e6b1e95781142668a2de8))

## [9.17.0](https://github.com/equinor/ecalc/compare/v9.16.6...v9.17.0) (2025-05-22) {/* #9170-2025-05-22 */}


### Features {/* #features-10 */}

* Add support for CONDITION(S) in Direct and Oil Type venting emitters ([#877](https://github.com/equinor/ecalc/issues/877)) ([066c1e4](https://github.com/equinor/ecalc/commit/066c1e4d9d1853809f5bfafad49951dd6a5f787c))


### Bug Fixes {/* #bug-fixes-37 */}

* compressor solver issue - make more robust ([#879](https://github.com/equinor/ecalc/issues/879)) ([835fd09](https://github.com/equinor/ecalc/commit/835fd096306225e3b3e1cd1793431e8e05e2fb16))
* ensure location is non-None to resolve backend type mismatch ([#884](https://github.com/equinor/ecalc/issues/884)) ([8152259](https://github.com/equinor/ecalc/commit/81522596f2badca6e791190d78a9cf5fe8c1cec5))
* key error speed ([#896](https://github.com/equinor/ecalc/issues/896)) ([07d604c](https://github.com/equinor/ecalc/commit/07d604ca653217ce318f58bad0c686237016a243))
* validate reading of resources ([#881](https://github.com/equinor/ecalc/issues/881)) ([ae71882](https://github.com/equinor/ecalc/commit/ae718821b4968ca6a9f12deb5cb7188f04183577))
* validate regularity ([#883](https://github.com/equinor/ecalc/issues/883)) ([31f95da](https://github.com/equinor/ecalc/commit/31f95da2cecb1d2dc005bc208ce6ef7b36a3547c))


### Documentation {/* #documentation-13 */}

* venting emitter conditions changelog and documentation ([#882](https://github.com/equinor/ecalc/issues/882)) ([a589ab4](https://github.com/equinor/ecalc/commit/a589ab49d5e8a553c1a8ea0398bdf58834c974b8))


### Miscellaneous Chores {/* #miscellaneous-chores-47 */}

* add rate and pressure for stream ([e592cff](https://github.com/equinor/ecalc/commit/e592cff5c205d5046a12d8abdf3bebbe6edbd06b))
* make sure enthalpy calculations for simplified train works with both scalar and array input ([#874](https://github.com/equinor/ecalc/issues/874)) ([2d87361](https://github.com/equinor/ecalc/commit/2d873619aa8af299bb233915d45c09442252231e))
* make sure single point compressor chart results are floats ([2d87361](https://github.com/equinor/ecalc/commit/2d873619aa8af299bb233915d45c09442252231e))
* remove click ([6ab7c70](https://github.com/equinor/ecalc/commit/6ab7c706bd366d506019c4bed86475bb0dec0bcb))
* upgrade dependencies for week 20. ([1073a77](https://github.com/equinor/ecalc/commit/1073a77b38311d66e6f3fa021fa912ab129f4a5c))
* upgrade dependencies for week 21. Auto-generated by devCalc ([#897](https://github.com/equinor/ecalc/issues/897)) ([4d0d91e](https://github.com/equinor/ecalc/commit/4d0d91e6e266927f6f42788d22fcabe6bd85d39a))
* use session fixture for neqsim service ([2a3fd87](https://github.com/equinor/ecalc/commit/2a3fd87702c34392aad39679291ce643a810a051))


### Code Refactoring {/* #code-refactoring-36 */}

* add evaluate method for stage given speed and target discharge pressure ([#895](https://github.com/equinor/ecalc/issues/895)) ([b910162](https://github.com/equinor/ecalc/commit/b910162f456493b2c2a65459b331677542c5d7d0))
* introduce PathID ([1dfeade](https://github.com/equinor/ecalc/commit/1dfeade3afb7b380d0f45310819dae0a4727da8c))
* making simplified compressor train point in time ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))
* making single speed compressor train point in time ([#878](https://github.com/equinor/ecalc/issues/878)) ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))
* making variable speed compressor train point in time ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))
* making variable speed multiple streams compressor train point in time ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))
* merge evaluate_rate_ps_pd and evaluate_rate_ps_pint_pd methods for compressor trains ([#875](https://github.com/equinor/ecalc/issues/875)) ([5338f13](https://github.com/equinor/ecalc/commit/5338f137b62928494456a855d4b80db3b41c394f))
* move and sentralize chart functionality in domain ([#894](https://github.com/equinor/ecalc/issues/894)) ([67ae37a](https://github.com/equinor/ecalc/commit/67ae37aa5a463a52104038b94a57e91982c0f88a))
* move TemporalProcessSystem to process ([7aab7c0](https://github.com/equinor/ecalc/commit/7aab7c04e91d99fd7c600fcbc812bf6e774b91e9))
* split EnergyComponent and TemporalProcessSystem ([d4c66be](https://github.com/equinor/ecalc/commit/d4c66bebd2c83fba5f5bc443310ed2d7bbbf051e))


### Tests {/* #tests-9 */}

* fix failing test ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))
* update snapshot ([d0a869c](https://github.com/equinor/ecalc/commit/d0a869c973285d7e582295ac95c22f2c4db7e99c))

## [9.16.6](https://github.com/equinor/ecalc/compare/v9.16.5...v9.16.6) (2025-04-25) {/* #9166-2025-04-25 */}


### Documentation {/* #documentation-14 */}

* added explanation about POWER_ADJUSTMENT_FACTOR ([#872](https://github.com/equinor/ecalc/issues/872)) ([7990935](https://github.com/equinor/ecalc/commit/799093506da337d76071d301d1dcb8d13aa8511a))


### Miscellaneous Chores {/* #miscellaneous-chores-48 */}

* add compressor stage abc ([04f1671](https://github.com/equinor/ecalc/commit/04f16710f082bcac57cae614b402b5e798555be4))

## [9.16.5](https://github.com/equinor/ecalc/compare/v9.16.4...v9.16.5) (2025-04-22) {/* #9165-2025-04-22 */}


### Bug Fixes {/* #bug-fixes-38 */}

* add stream definition ([5287795](https://github.com/equinor/ecalc/commit/52877951c028e8e9d63a0f815ed91875dbfa244c))


### Miscellaneous Chores {/* #miscellaneous-chores-49 */}

* upgrade dependencies for week 15. Auto-generated by devCalc ([#863](https://github.com/equinor/ecalc/issues/863)) ([2c54dee](https://github.com/equinor/ecalc/commit/2c54dee58774ba23cf9e821d94e42f866feab0c2))
* upgrade dependencies for week 17. Auto-generated by devCalc ([bb2a57e](https://github.com/equinor/ecalc/commit/bb2a57e8812f5e80f21741bbd05d690f3c22fe4f))


### Code Refactoring {/* #code-refactoring-37 */}

* move compressor models from core and dto ([#845](https://github.com/equinor/ecalc/issues/845)) ([91f65b6](https://github.com/equinor/ecalc/commit/91f65b652a10b997befd723c2d8082c7033da2ea))
* move generation of generic from input chart also for system ([710c813](https://github.com/equinor/ecalc/commit/710c813d6f1d66584e51a6001f908e9282fa886b))
* move generation of generic from input compressor chart ([#868](https://github.com/equinor/ecalc/issues/868)) ([710c813](https://github.com/equinor/ecalc/commit/710c813d6f1d66584e51a6001f908e9282fa886b))
* remove generic from process unit and system ([92c7457](https://github.com/equinor/ecalc/commit/92c74578a93b27d619c807e6ade03ea80cce6ff6))

## [9.16.4](https://github.com/equinor/ecalc/compare/v9.16.3...v9.16.4) (2025-04-08) {/* #9164-2025-04-08 */}


### Continuous Integration {/* #continuous-integration-14 */}

* issue with passing git ref ([bfb004d](https://github.com/equinor/ecalc/commit/bfb004dcde962cdc9f5a9afa33c9ec5113e4291c))

## [9.16.3](https://github.com/equinor/ecalc/compare/v9.16.2...v9.16.3) (2025-04-08) {/* #9163-2025-04-08 */}


### Continuous Integration {/* #continuous-integration-15 */}

* fix publish ([2f990de](https://github.com/equinor/ecalc/commit/2f990de54031159e38801da37883b321b88f885c))

## [9.16.2](https://github.com/equinor/ecalc/compare/v9.16.1...v9.16.2) (2025-04-08) {/* #9162-2025-04-08 */}


### Miscellaneous Chores {/* #miscellaneous-chores-50 */}

* test global neqsim service ([a9620fb](https://github.com/equinor/ecalc/commit/a9620fb4d2a007cce6e08ed6199fd2f98152f194))


### Continuous Integration {/* #continuous-integration-16 */}

* update release workflow ([987dde9](https://github.com/equinor/ecalc/commit/987dde9cbb9f73bf88000f0e0a2fc609b4681f64))

## [9.16.1](https://github.com/equinor/ecalc/compare/v9.16.0...v9.16.1) (2025-04-08) {/* #9161-2025-04-08 */}


### Miscellaneous Chores {/* #miscellaneous-chores-51 */}

* don't include component in tag ([b6e2e11](https://github.com/equinor/ecalc/commit/b6e2e119bf92e4df626fcf34bb4e5b3b63323f69))
* update changelog, remove bootstrap sha ([bec857c](https://github.com/equinor/ecalc/commit/bec857ce7276e7577feba60ac775caa8a83359ed))

## [9.16.0](https://github.com/equinor/ecalc/compare/v9.15.0...v9.16.0) (2025-04-04) {/* #9160-2025-04-04 */}


### Features {/* #features-11 */}

* implement ProcessSystem and ProcessUnit interfaces ([e8a981e](https://github.com/equinor/ecalc/commit/e8a981e1050b0b83391bd967fe4762369b7d6e8a))


### Bug Fixes {/* #bug-fixes-39 */}

* error propagation ([ffe83a3](https://github.com/equinor/ecalc/commit/e847bcda82f70c6492df331a21ac10ce513fa245))


### Miscellaneous Chores {/* #miscellaneous-chores-52 */}

* remove pydentic from core results ([#828](https://github.com/equinor/ecalc/issues/828)) ([eb24073](https://github.com/equinor/ecalc/commit/eb24073426a64868e5011d304c9119f6ba2f31c6))

## [9.15.0](https://github.com/equinor/ecalc/compare/v9.14.0...v9.15.0) (2025-04-04) {/* #9150-2025-04-04 */}


### Bug Fixes {/* #bug-fixes-40 */}

* make sure composition is normalised before calculating avg Mw ([#832](https://github.com/equinor/ecalc/issues/832)) ([d4f2f40](https://github.com/equinor/ecalc/commit/d4f2f4065b82364695ee92c4704cbf90239d0b3f))


### Miscellaneous Chores {/* #miscellaneous-chores-53 */}

* update rich to v14 ([#839](https://github.com/equinor/ecalc/issues/839)) ([92c455c](https://github.com/equinor/ecalc/commit/92c455cd1ad9fab15873d8caac40ceecceccb107))
* upgrade dependencies for week 13. Auto-generated by devCalc ([#835](https://github.com/equinor/ecalc/issues/835)) ([4df8282](https://github.com/equinor/ecalc/commit/4df8282dc6e9a07a89b33af9509d6e5ce1052318))
* upgrade dependencies for week 14. Auto-generated by devCalc ([#841](https://github.com/equinor/ecalc/issues/841)) ([33c4481](https://github.com/equinor/ecalc/commit/33c448181777133d590da5d59a0a3cf5272f65b8))


### Code Refactoring {/* #code-refactoring-38 */}

* improve thermo performance by refactor of Stream domain ([#840](https://github.com/equinor/ecalc/issues/840)) ([82d3814](https://github.com/equinor/ecalc/commit/82d3814442f47cd742545e9bc50788f5f0c47fb1))
* move avg molar mass calc to FluidComposition ([#836](https://github.com/equinor/ecalc/issues/836)) ([2130488](https://github.com/equinor/ecalc/commit/21304886229656dc24391d234d1518f452329bb0))

## [9.14.0](https://github.com/equinor/ecalc/compare/v9.13.1...v9.14.0) (2025-03-20) {/* #9140-2025-03-20 */}


### Bug Fixes {/* #bug-fixes-41 */}

* add missing check for maximum power in multiple stream compressor trains ([#830](https://github.com/equinor/ecalc/issues/830)) ([ec4d155](https://github.com/equinor/ecalc/commit/ec4d155e68c140422412d222a3d279a11aab3c16))
* stream using old method of getting fluid thermo engine ([#829](https://github.com/equinor/ecalc/issues/829)) ([61f865f](https://github.com/equinor/ecalc/commit/61f865fc8e117a72e1463f20ac1f7ca251eaf34e))
* update mix_neqsim_streams calculation ([#813](https://github.com/equinor/ecalc/issues/813)) ([15be981](https://github.com/equinor/ecalc/commit/15be981a4c4c5000dd1e117cdb516cdbbcc08c14))


### Miscellaneous Chores {/* #miscellaneous-chores-54 */}

* add test for maximum power in multiple streams compressor train ([ec4d155](https://github.com/equinor/ecalc/commit/ec4d155e68c140422412d222a3d279a11aab3c16))
* remove logger.exception for expected error ([553bc34](https://github.com/equinor/ecalc/commit/553bc341e146b2b59083eb569993e6ab5c446893))
* update changelog ([ec4d155](https://github.com/equinor/ecalc/commit/ec4d155e68c140422412d222a3d279a11aab3c16))
* upgrade dependencies for week 12. Auto-generated by devCalc ([#825](https://github.com/equinor/ecalc/issues/825)) ([5c6afeb](https://github.com/equinor/ecalc/commit/5c6afeb542484c4391dd5c08293d22ed4e72c503))

## [9.13.1](https://github.com/equinor/ecalc/compare/v9.13.0...v9.13.1) (2025-03-13) {/* #9131-2025-03-13 */}


### Continuous Integration {/* #continuous-integration-17 */}

* use latest v4 cache action ([71c9c38](https://github.com/equinor/ecalc/commit/71c9c3815bb085d6c6f11796781080c90e57b1a8))

## [9.13.0](https://github.com/equinor/ecalc/compare/v9.12.0...v9.13.0) (2025-03-13) {/* #9130-2025-03-13 */}


### Bug Fixes {/* #bug-fixes-42 */}

* avoid breaking results when removing v2 ([c72367a](https://github.com/equinor/ecalc/commit/c72367addd56c22be8ef6d9a71b02487ecff632d))
* error message when variables are unsolvable ([6b67de8](https://github.com/equinor/ecalc/commit/6b67de86e592fc4f963a85002126556fa3147edf))
* issue with empty optional keywords ([e405c0b](https://github.com/equinor/ecalc/commit/e405c0b507bca513a936b0308ced91aee2f09114))
* remove v2 consumers ([cee621f](https://github.com/equinor/ecalc/commit/cee621fa31542c0c15144aabc1666e2da599caff))


### Miscellaneous Chores {/* #miscellaneous-chores-55 */}

* fix doc templates ([#806](https://github.com/equinor/ecalc/issues/806)) ([548b59f](https://github.com/equinor/ecalc/commit/548b59f504f8fab96474e25a805c322bc5c9fac5))
* pyupgrade pre commit ([#818](https://github.com/equinor/ecalc/issues/818)) ([4e5ca92](https://github.com/equinor/ecalc/commit/4e5ca92a609b451477eb2d15906dce7bb07ae2cb))
* remove pydantic from domain process core compressor ([#820](https://github.com/equinor/ecalc/issues/820)) ([ba2ac1a](https://github.com/equinor/ecalc/commit/ba2ac1a6c9deccb3903528d2a83777cca15005d2))
* remove pydantic from domain process dto ([#814](https://github.com/equinor/ecalc/issues/814)) ([f1ec329](https://github.com/equinor/ecalc/commit/f1ec32959882cdd61b2cdb972bf7b6e856153312))
* upgrade dependencies for week 09. Auto-generated by devCalc ([18f3b95](https://github.com/equinor/ecalc/commit/18f3b9563d59845ed0cd655e2cb92d48dc175d73))
* upgrade dependencies for week 10. Auto-generated by devCalc ([f6b2704](https://github.com/equinor/ecalc/commit/f6b270487adf9a0ba35c2998cb0dd7c76fea9073))
* upgrade dependencies for week 10. Auto-generated by devCalc ([6f827b0](https://github.com/equinor/ecalc/commit/6f827b0bd0dc9c887bff48807aa501f3877d179d))
* upgrade dependencies for week 11. Auto-generated by devCalc ([b290498](https://github.com/equinor/ecalc/commit/b29049812c43d8e4b5869cd609df84b41e8c935e))


### Code Refactoring {/* #code-refactoring-39 */}

* move models to domain ([341c280](https://github.com/equinor/ecalc/commit/341c280101b26b6ef102b32e9c66a0b1da5b7048))
* move pump models from dto and core into same module ([#808](https://github.com/equinor/ecalc/issues/808)) ([0879cec](https://github.com/equinor/ecalc/commit/0879cecc115f5e1e63a453c7d6fe1ca682ffcc53))
* remove unused energy model method ([696a93e](https://github.com/equinor/ecalc/commit/696a93e676fbdd56411967ccfe0244f730ec669b))
* remove unused merge functionality ([3182607](https://github.com/equinor/ecalc/commit/31826078c5b70b0d9ac12cf3ebff8bcfd6468e62))

## [9.12.0](https://github.com/equinor/ecalc/compare/v9.11.0...v9.12.0) (2025-02-21) {/* #9120-2025-02-21 */}


### Features {/* #features-12 */}

* manually control java process for neqsim ([7b1ff3b](https://github.com/equinor/ecalc/commit/7b1ff3bf19328ed6307704e98550f19ac5d5c94a))
* re-introduce co2 intensity in results ([#788](https://github.com/equinor/ecalc/issues/788)) ([54bb7d8](https://github.com/equinor/ecalc/commit/54bb7d8e413a54e28469263a5dfe6b1041599e02))


### Documentation {/* #documentation-15 */}

* update changelog negative rates ([#799](https://github.com/equinor/ecalc/issues/799)) ([8a20828](https://github.com/equinor/ecalc/commit/8a208281cf418395093e8287285a4b6f8e69725c))


### Miscellaneous Chores {/* #miscellaneous-chores-56 */}

* invalidate negative fuel rates in direct consumer function ([#795](https://github.com/equinor/ecalc/issues/795)) ([6e5527a](https://github.com/equinor/ecalc/commit/6e5527af439d984c59780d9156ad18dacfe034a8))
* remove create-jira-release ([508a2f9](https://github.com/equinor/ecalc/commit/508a2f9801f6b73f0b2de25b2df057ee3ff05e4e))
* remove intensities from asset dto ([#798](https://github.com/equinor/ecalc/issues/798)) ([8a3fdba](https://github.com/equinor/ecalc/commit/8a3fdbae38e243c28a58ebb975cf66e5404c37ae))
* remove intensities from json results ([#796](https://github.com/equinor/ecalc/issues/796)) ([3f9cc78](https://github.com/equinor/ecalc/commit/3f9cc78db7987e3f4716bef0adfbeb3b4805551d))
* update code owners ([0e915a5](https://github.com/equinor/ecalc/commit/0e915a5cd50988aa60bb781bed15443edb4c2428))
* upgrade dependencies for week 08. Auto-generated by devCalc ([#797](https://github.com/equinor/ecalc/issues/797)) ([bb48332](https://github.com/equinor/ecalc/commit/bb48332213fdfca75d31386ae22c6954d2bec4a8))


### Tests {/* #tests-10 */}

* test example cases validity ([2c5110d](https://github.com/equinor/ecalc/commit/2c5110d90965f574b1f123dc0196d644cdc96883))

## [9.11.0](https://github.com/equinor/ecalc/compare/v9.10.0...v9.11.0) (2025-02-14) {/* #9110-2025-02-14 */}


### Documentation {/* #documentation-16 */}

* explain how ecalc handles time ([#639](https://github.com/equinor/ecalc/issues/639)) ([3460d7e](https://github.com/equinor/ecalc/commit/3460d7e4bb812eea3463474e7d217dacd48106e1))


### Miscellaneous Chores {/* #miscellaneous-chores-57 */}

* move expression evaluator to components ([#776](https://github.com/equinor/ecalc/issues/776)) ([24ca8bf](https://github.com/equinor/ecalc/commit/24ca8bfd7bdbe664bad44b7691e9b45187cccfdf))
* upgrade dependencies for week 07. Auto-generated by devCalc ([#786](https://github.com/equinor/ecalc/issues/786)) ([fccc33a](https://github.com/equinor/ecalc/commit/fccc33afb79e74f7638f334539f1ec0df1835148))


### Code Refactoring {/* #code-refactoring-40 */}

* move energy from application to domain ([#784](https://github.com/equinor/ecalc/issues/784)) ([20408c9](https://github.com/equinor/ecalc/commit/20408c91e053ca53f6f46ce0facc05dcd8942ade))
* store results in fuel and electricity components ([#785](https://github.com/equinor/ecalc/issues/785)) ([6e8d1a3](https://github.com/equinor/ecalc/commit/6e8d1a33c94dd99048bf012452f64443681c6b19))

## [9.10.0](https://github.com/equinor/ecalc/compare/v9.9.0...v9.10.0) (2025-02-03) {/* #9100-2025-02-03 */}


### Miscellaneous Chores {/* #miscellaneous-chores-58 */}

* upgrade dependencies for week 06. Auto-generated by devCalc ([#780](https://github.com/equinor/ecalc/issues/780)) ([7a985c5](https://github.com/equinor/ecalc/commit/7a985c597ce47e5fc78f7db1aee972a5faf9a662))

## [9.9.0](https://github.com/equinor/ecalc/compare/v9.8.0...v9.9.0) (2025-01-30) {/* #990-2025-01-30 */}


### Bug Fixes {/* #bug-fixes-43 */}

* issue when not resolving reference ([9dc1705](https://github.com/equinor/ecalc/commit/9dc170503dd80e3b537fa5015e6f42c9124ab84a))


### Miscellaneous Chores {/* #miscellaneous-chores-59 */}

* remove unused file ([a61a6ce](https://github.com/equinor/ecalc/commit/a61a6ce0dc0a33168d3cd9b71780a164e43bfdb8))

## [9.8.0](https://github.com/equinor/ecalc/compare/v9.7.0...v9.8.0) (2025-01-28) {/* #980-2025-01-28 */}


### Bug Fixes {/* #bug-fixes-44 */}

* **cli:** include timesteps in json ([f44516c](https://github.com/equinor/ecalc/commit/f44516c643db39b48eacf925ceb1937851b5b505))
* issue with list when np array is expected ([53323f9](https://github.com/equinor/ecalc/commit/53323f918b418ece47b4642d9845f92513cfa096))


### Documentation {/* #documentation-17 */}

* add missing migration guide change ([#768](https://github.com/equinor/ecalc/issues/768)) ([5122564](https://github.com/equinor/ecalc/commit/51225645cbcff1c9348fb377db0c1e1d893ddd7e))
* fix erroneous markdown syntax ([#769](https://github.com/equinor/ecalc/issues/769)) ([4a1bc41](https://github.com/equinor/ecalc/commit/4a1bc412df09444dc2be56d9ced1d748f5195f3d))
* migration guide ecalc 9.6 ([#766](https://github.com/equinor/ecalc/issues/766)) ([ebd27e7](https://github.com/equinor/ecalc/commit/ebd27e7059a8578e901d2bd19e49cf45ae92efda))
* update generic workflow in docs ([#420](https://github.com/equinor/ecalc/issues/420)) ([a083839](https://github.com/equinor/ecalc/commit/a0838393ea3faec3dd2f1e1707480106330c0583))


### Miscellaneous Chores {/* #miscellaneous-chores-60 */}

* upgrade dependencies for week 04. Auto-generated by devCalc ([#774](https://github.com/equinor/ecalc/issues/774)) ([646e509](https://github.com/equinor/ecalc/commit/646e509bbe8e7671e2648d1f50d591ca74bea312))
* upgrade dependencies for week 05. Auto-generated by devCalc ([7bf8518](https://github.com/equinor/ecalc/commit/7bf8518edf4f824f91d2079e2e008cc0d145c585))

## [9.7.0](https://github.com/equinor/ecalc/compare/v9.6.0...v9.7.0) (2025-01-15) {/* #970-2025-01-15 */}


### Miscellaneous Chores {/* #miscellaneous-chores-61 */}

* remove pydantic validation from dto classes ([#740](https://github.com/equinor/ecalc/issues/740)) ([4eff086](https://github.com/equinor/ecalc/commit/4eff0860cdb5136cfa78b0dd9a47230e842f6ed3))
* revert changes in validation error and update dto exceptions ([#764](https://github.com/equinor/ecalc/issues/764)) ([0537f20](https://github.com/equinor/ecalc/commit/0537f2075bf01feae8fd28f0142951957e85b63c))
* update validation error to allow string or none ([#763](https://github.com/equinor/ecalc/issues/763)) ([a5b491d](https://github.com/equinor/ecalc/commit/a5b491d4f8cf4ac3060c14b132de32775bca0b3c))
* upgrade dependencies for week 03. Auto-generated by devCalc ([#761](https://github.com/equinor/ecalc/issues/761)) ([b9017c5](https://github.com/equinor/ecalc/commit/b9017c5ad731ef93e12d363e28624bddbe804aa6))

## [9.6.0](https://github.com/equinor/ecalc/compare/v9.5.0...v9.6.0) (2025-01-10) {/* #960-2025-01-10 */}


### Bug Fixes {/* #bug-fixes-45 */}

* poetry in pipeline ([#760](https://github.com/equinor/ecalc/issues/760)) ([f544f2e](https://github.com/equinor/ecalc/commit/f544f2e041aefc13e4d12346bc3f13e9854ea925))


### Documentation {/* #documentation-18 */}

* remove reference to internal documents ([#758](https://github.com/equinor/ecalc/issues/758)) ([61c0d2f](https://github.com/equinor/ecalc/commit/61c0d2f490e54a50208d6fd63934b30a5d47af1c))

## [9.5.0](https://github.com/equinor/ecalc/compare/v9.4.0...v9.5.0) (2025-01-10) {/* #950-2025-01-10 */}


### Miscellaneous Chores {/* #miscellaneous-chores-62 */}

* increase memory available to neqsim ([#756](https://github.com/equinor/ecalc/issues/756)) ([fd2ee64](https://github.com/equinor/ecalc/commit/fd2ee640818ce2e79c3145944a24ae7c91a5ea86))

## [9.4.0](https://github.com/equinor/ecalc/compare/v9.3.0...v9.4.0) (2025-01-06) {/* #940-2025-01-06 */}


### Documentation {/* #documentation-19 */}

* update v9.2 and v9.2 changelogs ([ed27c0a](https://github.com/equinor/ecalc/commit/ed27c0aa3ff15a11f2b15193f073d4fdb9753eb8))


### Miscellaneous Chores {/* #miscellaneous-chores-63 */}

* auto-generated by devcalc ([#751](https://github.com/equinor/ecalc/issues/751)) ([848d2c5](https://github.com/equinor/ecalc/commit/848d2c5eeed413bd86d67f10ea06be3bf5b5a5f3))
* specify poetry version in ci ([#753](https://github.com/equinor/ecalc/issues/753)) ([0a32320](https://github.com/equinor/ecalc/commit/0a32320e711d1909e18c1b881e5e7dacf1a7d712))
* upgrade dependencies for week 02. Auto-generated by devCalc ([#752](https://github.com/equinor/ecalc/issues/752)) ([aa75ca4](https://github.com/equinor/ecalc/commit/aa75ca47e7887850c3e465b0180f8e1cf5bc5850))
* upgrade numpy version and set a numpy depr. warning to not error ([#750](https://github.com/equinor/ecalc/issues/750)) ([ac999db](https://github.com/equinor/ecalc/commit/ac999db0240efc7cb26ebf6f017991b635d8f82c))

## [9.3.0](https://github.com/equinor/ecalc/compare/v9.2.0...v9.3.0) (2024-12-19) {/* #930-2024-12-19 */}


### Bug Fixes {/* #bug-fixes-46 */}

* delta profile when 2 result sets have different periods ([#741](https://github.com/equinor/ecalc/issues/741)) ([52359f1](https://github.com/equinor/ecalc/commit/52359f1a6bff1e3e097f08429602314fe804a1e2))
* don't raise error when missing time series on token collection ([65d417a](https://github.com/equinor/ecalc/commit/65d417aeeac4c3d03ae86418bbf04d84579a25ff))
* electricity consumer was not included in duplicate names ([e3e1e6a](https://github.com/equinor/ecalc/commit/e3e1e6a864cb24ea7dc0519f4a8adb9c8cffc31c))
* ensure emission names are unique ([2bbb989](https://github.com/equinor/ecalc/commit/2bbb989e166783f48f710df4c1f8b0de045586ef))
* ensure unique names across facility_inputs and models ([0b5e0ce](https://github.com/equinor/ecalc/commit/0b5e0ce4fc3adf69e1508e2f768eae67a31f2d9a))
* ensure unique time_series names ([813b500](https://github.com/equinor/ecalc/commit/813b5006878fa4fce9b960cbefa58c81dae7324f))


### Documentation {/* #documentation-20 */}

* remove api reference ([#732](https://github.com/equinor/ecalc/issues/732)) ([a56ac26](https://github.com/equinor/ecalc/commit/a56ac26b3a792742a44039c233a74d9615844c50))


### Miscellaneous Chores {/* #miscellaneous-chores-64 */}

* minor fixes in builders ([9b54325](https://github.com/equinor/ecalc/commit/9b54325fe8c21d2e02da7b20b3ef2002febe3f96))
* mypy fixes ([add6842](https://github.com/equinor/ecalc/commit/add6842514daa33a9139598d81887889b38dab56))
* pin ubuntu runner images ([ccbfe69](https://github.com/equinor/ecalc/commit/ccbfe69369413831d6130ebd22b1eca2d06dfc1d))
* update pre-commit to v4 ([#742](https://github.com/equinor/ecalc/issues/742)) ([8542c6b](https://github.com/equinor/ecalc/commit/8542c6b015922e50f554180be7f315f447d9a2ac))
* upgrade dependencies for week 49. Auto-generated by devCalc ([fe2a52e](https://github.com/equinor/ecalc/commit/fe2a52e6cdda3ee8924886e6d95f5289dd8b129d))
* upgrade dependencies for week 50. Auto-generated by devCalc ([#733](https://github.com/equinor/ecalc/issues/733)) ([1390f21](https://github.com/equinor/ecalc/commit/1390f21c541fe035c32951f1005fc618194967ec))
* upgrade dependencies for week 51. Auto-generated by devCalc ([#744](https://github.com/equinor/ecalc/issues/744)) ([48d4bb2](https://github.com/equinor/ecalc/commit/48d4bb2cdfc29e9af9f70ed73eb6f4dc4891f49f))


### Code Refactoring {/* #code-refactoring-41 */}

* move to energy components ([#737](https://github.com/equinor/ecalc/issues/737)) ([f9cf0da](https://github.com/equinor/ecalc/commit/f9cf0da22ea3d9fc2ed9dc8952a979bec8912305))
* remove unused core specs ([eab4920](https://github.com/equinor/ecalc/commit/eab4920148e7f80dbda5a41a10d411588c39d739))

## [9.2.0](https://github.com/equinor/ecalc/compare/v9.1.0...v9.2.0) (2024-11-29) {/* #920-2024-11-29 */}


### Features {/* #features-13 */}

* get json schema for ecalc yaml in cli ([#715](https://github.com/equinor/ecalc/issues/715)) ([43bf19a](https://github.com/equinor/ecalc/commit/43bf19ad72c0a1d66f45660940ed5d386a580f7f))


### Bug Fixes {/* #bug-fixes-47 */}

* check that time series file exists ([#716](https://github.com/equinor/ecalc/issues/716)) ([b2daf23](https://github.com/equinor/ecalc/commit/b2daf232dfe94cb5ba970dada2cade04d19aa0e8))
* flow diagram generation ([b7a6dc9](https://github.com/equinor/ecalc/commit/b7a6dc9db499da7ab5ffaadd4d919e9a82e1b6f1))
* get max standard rate when compressor train has downstream choke ([#703](https://github.com/equinor/ecalc/issues/703)) ([c22aaaf](https://github.com/equinor/ecalc/commit/c22aaaf2bce217ec357db9e4f198bbe55908ebcf))
* raise error if yaml file is empty or not a valid yaml object ([#712](https://github.com/equinor/ecalc/issues/712)) ([79f0072](https://github.com/equinor/ecalc/commit/79f00721e31b53685ee1e48ea9c7afe75a162ef6))


### Documentation {/* #documentation-21 */}

* docs were not correctly updated for v9.1 release ([#717](https://github.com/equinor/ecalc/issues/717)) ([fc849bd](https://github.com/equinor/ecalc/commit/fc849bd3a5dd0351ae51a73000cd09727be3b972))


### Miscellaneous Chores {/* #miscellaneous-chores-65 */}

* create new yaml builders for testing ([#708](https://github.com/equinor/ecalc/issues/708)) ([d942897](https://github.com/equinor/ecalc/commit/d94289725aa73d1bbfe465ee108d4b8fa03e89e4))
* fix codeowners after tests moved ([b9e86d9](https://github.com/equinor/ecalc/commit/b9e86d9600756d6cbb86bff850663faf2ce03baf))
* update dependencies week 48 ([#718](https://github.com/equinor/ecalc/issues/718)) ([ad17d3c](https://github.com/equinor/ecalc/commit/ad17d3c1256383874c685109ba9d79d9f8c779e7))
* upgrade dependencies for week 47 ([09929cb](https://github.com/equinor/ecalc/commit/09929cbc71773009be011616ab19823bbbb8345e))
* use builders for ltp tests ([#711](https://github.com/equinor/ecalc/issues/711)) ([062f3f4](https://github.com/equinor/ecalc/commit/062f3f4309d3e9f31daf49ff3928c2d90f7088b3))


### Code Refactoring {/* #code-refactoring-42 */}

* create energy interfaces ([9527609](https://github.com/equinor/ecalc/commit/95276099dfdaa4e78da475aa3c96700ab16b7dcf))
* implement emitter interface ([c463ba8](https://github.com/equinor/ecalc/commit/c463ba8b8bdb5e7333b9401a9a49ae4d21475bb6))
* move EosModel into fluid ([82b68a5](https://github.com/equinor/ecalc/commit/82b68a573d6f35b657b9ec3eaf4494143615f5ae))
* move fluid.py into common ([e3973aa](https://github.com/equinor/ecalc/commit/e3973aa27e6bcca588aca238ed803a08b2f66efd))
* remove dto from CompressorWithTurbine ([dc7092b](https://github.com/equinor/ecalc/commit/dc7092bbe1e4f60eabcbbec7dd81449cfe908e45))
* remove dto import in core turbine ([1259672](https://github.com/equinor/ecalc/commit/12596722268af6ce6ae11126784097c7279d2a49))
* use builders in venting emitter tests ([#714](https://github.com/equinor/ecalc/issues/714)) ([da54989](https://github.com/equinor/ecalc/commit/da54989e8b6cf951f86b248ea4e230dce6865986))

## [9.1.0](https://github.com/equinor/ecalc/compare/v9.0.0...v9.1.0) (2024-11-14) {/* #910-2024-11-14 */}


### Bug Fixes {/* #bug-fixes-48 */}

* bug in get maximum standard rate for variable speed train with maximum power ([#694](https://github.com/equinor/ecalc/issues/694)) ([42ce562](https://github.com/equinor/ecalc/commit/42ce56288328daa4b761d5a54c53b638edb8ae54))
* max standard rate when pressure control is UPSTREAM_CHOKE ([#661](https://github.com/equinor/ecalc/issues/661)) ([962ce42](https://github.com/equinor/ecalc/commit/962ce4202551af6d26923df2e4011ea3f0e8fb9e))
* missing discriminator keyword error message ([a0ee229](https://github.com/equinor/ecalc/commit/a0ee229a88709aa1b96a8fb9b6f644e7d256105c))


### Documentation {/* #documentation-22 */}

* adding figure to show surge line, control margin and stonewall on compressor chart ([#695](https://github.com/equinor/ecalc/issues/695)) ([cdf301b](https://github.com/equinor/ecalc/commit/cdf301b950d82985ceb5c825c8382a1e5126e2b1))
* change readme for test folder to include changes to docker-compose file ([00cb459](https://github.com/equinor/ecalc/commit/00cb4598b6a8efe6c3f37be1d5639bff5bb145fe))
* try to make release-please create pr for 9.1.0 ([#679](https://github.com/equinor/ecalc/issues/679)) ([adb5bf5](https://github.com/equinor/ecalc/commit/adb5bf5b35f3d6f776b83c42af1f63383be212ca))
* update docs and migration guide with new requirements for control margin and generic charts ([#686](https://github.com/equinor/ecalc/issues/686)) ([f2c939f](https://github.com/equinor/ecalc/commit/f2c939fd20b02022e4085d54daff5ec8666df574))


### Miscellaneous Chores {/* #miscellaneous-chores-66 */}

* bump NeqSim version to 3.0.5 ([#693](https://github.com/equinor/ecalc/issues/693)) ([e2bef51](https://github.com/equinor/ecalc/commit/e2bef51dc8a9ed1ef4e7abe26a7060802d04e3d0))
* changing algorithm for get max rate for streams ([#684](https://github.com/equinor/ecalc/issues/684)) ([c13ae30](https://github.com/equinor/ecalc/commit/c13ae303e8388b89abb42048b9a88640bb40cc26))
* clean up TimeSeriesRate and remove reindex from consumer ([#668](https://github.com/equinor/ecalc/issues/668)) ([c435999](https://github.com/equinor/ecalc/commit/c435999d24ee2615b440154e76e0fdb1f807e9b1))
* move tests outside src directory ([1fca841](https://github.com/equinor/ecalc/commit/1fca8414056723623c037169483efb790f748b4a))
* remove extensions from devcontainer not needed ([#674](https://github.com/equinor/ecalc/issues/674)) ([5399a92](https://github.com/equinor/ecalc/commit/5399a9242cc09b23a9b074b43abb6ded24fd96c2))
* remove warning stating that control margin is experimental ([#692](https://github.com/equinor/ecalc/issues/692)) ([45ad389](https://github.com/equinor/ecalc/commit/45ad389b7f3538d1ae8e15a2d2158ec482f028d9))
* update dependencies week 46 ([#696](https://github.com/equinor/ecalc/issues/696)) ([6bd1a7a](https://github.com/equinor/ecalc/commit/6bd1a7a2619845e5724cc7f978031f40bc8aa3d4))
* update docs for running tests ([97245f2](https://github.com/equinor/ecalc/commit/97245f29a8084feb633b8b5620e9e98fa4514953))
* upgrade dependencies for week 45 ([#689](https://github.com/equinor/ecalc/issues/689)) ([1980b11](https://github.com/equinor/ecalc/commit/1980b110390022ae805bccab0b07ef0b05d4c64b))


### Tests {/* #tests-11 */}

* add new service to test/docker-compose.yml to run all tests ([d3b132e](https://github.com/equinor/ecalc/commit/d3b132ea7ab0ecda4aca707694daef4b8fd92287))
* add pytest filterwarnings with error::DeprecationWarning as baseline ([87e2d8a](https://github.com/equinor/ecalc/commit/87e2d8ab7b30cf11f1f83d48d0cd9768cd14c80f))
* allow both validation and not in yaml builders ([ec32fc8](https://github.com/equinor/ecalc/commit/ec32fc8faee6f8236b57b4b6f8a94142470bd556))
* introduce yaml builders ([75a73a8](https://github.com/equinor/ecalc/commit/75a73a879ee54426e3ac8620398b3dd3769d2652))
* remove unnecessary asset configuration service ([9543bfb](https://github.com/equinor/ecalc/commit/9543bfbe9ea5c11745fc53f246d8ed46de15d1b8))
* resource- and configuration service fixtures ([7775eb8](https://github.com/equinor/ecalc/commit/7775eb80c25e4746fd6c204c1660d800b19c5293))
* simplify venting emitter error tests ([2191c52](https://github.com/equinor/ecalc/commit/2191c5271898aa2ef1b9d657a28d050e61d9e714))

## [9.0.0](https://github.com/equinor/ecalc/compare/v8.26.0...v9.0.0) (2024-10-31) {/* #900-2024-10-31 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-4 */}

* control margin required for compressors ([#635](https://github.com/equinor/ecalc/issues/635))

### Bug Fixes {/* #bug-fixes-49 */}

* missing validation on venting emitter type oil volume ([#662](https://github.com/equinor/ecalc/issues/662)) ([68ef074](https://github.com/equinor/ecalc/commit/68ef074337cf6d36872462113410b4cc32aff361))
* some consumer or emitter validation ([7f808da](https://github.com/equinor/ecalc/commit/7f808dac711d1bcf619e6832558065371f011206))
* support python types in DiscriminatorWithFallback ([44dbb50](https://github.com/equinor/ecalc/commit/44dbb503f13af0c01da8f09f0ddec24948a0fb8b))
* validate lengths after data validation ([a2e3f59](https://github.com/equinor/ecalc/commit/a2e3f595611550ee8dabc8d39fe164eab953e03b))


### Documentation {/* #documentation-23 */}

* changed from dockerfile to docker-compose.yml ([48732d4](https://github.com/equinor/ecalc/commit/48732d497783c755434093465a806ab02fa99402))
* inform how to run tests locally ([#675](https://github.com/equinor/ecalc/issues/675)) ([15fdf2f](https://github.com/equinor/ecalc/commit/15fdf2fc6d884084fc00a8b375bc22defdb89018))


### Miscellaneous Chores {/* #miscellaneous-chores-67 */}

* automatic ruff fixes for python 3.11 ([77897a4](https://github.com/equinor/ecalc/commit/77897a45292d99e6a3c3cc04f8dcbd5f1973568e))
* avoid tests to reference other tests except fixtures ([4b15aab](https://github.com/equinor/ecalc/commit/4b15aab00c5c187026ce561ceaae41bce07fed94))
* back to python 3.8 to make 3.11 changes in separate commit ([6e88619](https://github.com/equinor/ecalc/commit/6e8861981f5393f96ab6f2cddd54c5e5eff9cdd0))
* change to use python 3.11 as default ([d2a9145](https://github.com/equinor/ecalc/commit/d2a9145d02499657a6ca97e8d0146e3d76b72825))
* control margin required for compressors ([#635](https://github.com/equinor/ecalc/issues/635)) ([2b3ea2a](https://github.com/equinor/ecalc/commit/2b3ea2a8133a71ad54274bfbdf9172dadbfd730d))
* make it easier to generate changelog on release ([#660](https://github.com/equinor/ecalc/issues/660)) ([66c7c10](https://github.com/equinor/ecalc/commit/66c7c100390601267eba80ba62916592e37e0984))
* make ruff happy ([9d7d23f](https://github.com/equinor/ecalc/commit/9d7d23fbea0c39d2bb29ebec52756ca1455e7e33))
* more info on python 3.11 minimum ([8664182](https://github.com/equinor/ecalc/commit/8664182b3df280b2443f487bd9395f77228eeaab))
* refix additional python 3.11 ruff complaints ([0a711a3](https://github.com/equinor/ecalc/commit/0a711a382f97fded6e08edc5f731ae8895c52b63))
* release 9.0.0 ([#677](https://github.com/equinor/ecalc/issues/677)) ([c4f238a](https://github.com/equinor/ecalc/commit/c4f238a89bbc1bafefbd911c153f21eaceeb8413))
* remove python 3.8,3.9,3.10, add 3.13 support ([bd592b4](https://github.com/equinor/ecalc/commit/bd592b4c82df80d9af43bca60ba7f200218463fc))
* remove unused code ([dbdb6dd](https://github.com/equinor/ecalc/commit/dbdb6dde23689456b786e436404349930474ee2d))
* remove unused code ([436c05b](https://github.com/equinor/ecalc/commit/436c05b55f6d1b6b00117113cb1e9a78d30d9a11))
* run ruff with python 3.11 ([2981ced](https://github.com/equinor/ecalc/commit/2981ced3a1c1bc2e5ec24a540d71921705aa9afb))
* update changelog regarding python support ([2e8cb13](https://github.com/equinor/ecalc/commit/2e8cb13f7e42578cf8202757374e1829fde15d8b))
* update pr template to reflect next.md change ([dcbd43a](https://github.com/equinor/ecalc/commit/dcbd43a89046cc658e006eac4296171006a866dd))
* update to python 3.11 syntax ([a2c4a74](https://github.com/equinor/ecalc/commit/a2c4a74d74aba486820d52552d1a5ae3c7678ff9))
* upgrade dependencies for week 43 ([#657](https://github.com/equinor/ecalc/issues/657)) ([19ef808](https://github.com/equinor/ecalc/commit/19ef8085bac0281519453c7948aa435608f0169e))


### Code Refactoring {/* #code-refactoring-43 */}

* consumer system v2 types ([a7177b1](https://github.com/equinor/ecalc/commit/a7177b1795067baba0878dfe3779474595a34faf))
* move generator to formatter ([0937014](https://github.com/equinor/ecalc/commit/09370148889e4d8161bb48838fcd27199fac5f8c))
* numpy2 ready - avoid Numpy DeprecationWarnings ([7cbf9db](https://github.com/equinor/ecalc/commit/7cbf9dba5a382a1c67c4cf4659378a94d5ee5228))
* reference service interface ([d8f28ab](https://github.com/equinor/ecalc/commit/d8f28ab3235a25bcc0fcae20f4e39551db164d59))
* set defaults in yaml ([cdf3864](https://github.com/equinor/ecalc/commit/cdf38640a33e7db84d51149a07048b9e359ddfcd))
* use Periods instead of datetime for temporal model dicts ([4068795](https://github.com/equinor/ecalc/commit/4068795917d5591ea6abdab8f3e04c502e222468))


### Tests {/* #tests-12 */}

* remove dto cases ([400374d](https://github.com/equinor/ecalc/commit/400374d34a1614203ff07d6803d5cbdfc1990527))
* update and fix tests ([7c1f2e6](https://github.com/equinor/ecalc/commit/7c1f2e6deed557388763f72454f7ad9dd8c25a0b))
* use pytest marker and run stp/ltp tests in Docker ([c304705](https://github.com/equinor/ecalc/commit/c304705e45808fc2bf81757fb7a18375b154399e))
* use yaml model in requested pressure test ([8c855e1](https://github.com/equinor/ecalc/commit/8c855e10a9817aa41c922d25c1d9b3a5ea74ba9e))

## [8.26.0](https://github.com/equinor/ecalc/compare/v8.25.0...v8.26.0) (2024-10-16) {/* #8260-2024-10-16 */}


### Bug Fixes {/* #bug-fixes-50 */}

* remove emission intensities ([#637](https://github.com/equinor/ecalc/issues/637)) ([fb2b638](https://github.com/equinor/ecalc/commit/fb2b638de4b80c45cdf1ce454b6d00d4b7f1ec22))


### Miscellaneous Chores {/* #miscellaneous-chores-68 */}

* update deps week 45 ([#649](https://github.com/equinor/ecalc/issues/649)) ([f895c8d](https://github.com/equinor/ecalc/commit/f895c8d57d362c2d7507044c2f05ec368f9017f9))


### Code Refactoring {/* #code-refactoring-44 */}

* exporter queries ([8d35f85](https://github.com/equinor/ecalc/commit/8d35f852d33772c9dee3a742824c385c5c963bb8))


### Tests {/* #tests-13 */}

* use column id instead of index ([2760c05](https://github.com/equinor/ecalc/commit/2760c055627fef88336cf87f78fa0478da53940c))

## [8.25.0](https://github.com/equinor/ecalc/compare/v8.24.0...v8.25.0) (2024-10-10) {/* #8250-2024-10-10 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-5 */}

* **cli:** Removed `ecalc show results` from the cli. This feature is assumed to be of little use and causes additional maintenance.

### Features {/* #features-14 */}

* **cli:** remove ecalc show results command ([6d1f104](https://github.com/equinor/ecalc/commit/6d1f104cfdff065fc36b2dbb0acc9ee2c86cee68))


### Miscellaneous Chores {/* #miscellaneous-chores-69 */}

* update dependencies week 41 ([#643](https://github.com/equinor/ecalc/issues/643)) ([3c4c778](https://github.com/equinor/ecalc/commit/3c4c778ff6402a1ab0d76c33858647ba1f01104b))


### Tests {/* #tests-14 */}

* test yaml categories instead of dto ([29cdaab](https://github.com/equinor/ecalc/commit/29cdaab4289e212b28a237437a22c61756ab9185))

## [8.24.0](https://github.com/equinor/ecalc/compare/v8.23.0...v8.24.0) (2024-10-02) {/* #8240-2024-10-02 */}


### Bug Fixes {/* #bug-fixes-51 */}

* make sure default pressure control is set for all trains ([b233444](https://github.com/equinor/ecalc/commit/b233444fb1fb0fda5ee835ff4602bdf1eb79ffdc))


### Miscellaneous Chores {/* #miscellaneous-chores-70 */}

* create variables map protocol for use in core ([#623](https://github.com/equinor/ecalc/issues/623)) ([85ab065](https://github.com/equinor/ecalc/commit/85ab0652a7137d98fa460a1a1d78355035868878))
* Ecalc-1622 setup devcontainer ([#624](https://github.com/equinor/ecalc/issues/624)) ([a7b7b10](https://github.com/equinor/ecalc/commit/a7b7b1070c76e37dff32b5b87714a706a300f680))
* update dependencies ([039262a](https://github.com/equinor/ecalc/commit/039262afbeafbdd06f66b8800cb012c7d1cf8084))

## [8.23.0](https://github.com/equinor/ecalc/compare/v8.22.0...v8.23.0) (2024-09-26) {/* #8230-2024-09-26 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-6 */}

* H2O no longer supported in fluid composition, use 'water'

### Features {/* #features-15 */}

* add adjustment factor for models (new) ([#611](https://github.com/equinor/ecalc/issues/611)) ([63010f3](https://github.com/equinor/ecalc/commit/63010f3b5c3ec27cd2606e3ce2ef0d38a540cd1b))


### Documentation {/* #documentation-24 */}

* add ecalc selftest gif ([#626](https://github.com/equinor/ecalc/issues/626)) ([738815e](https://github.com/equinor/ecalc/commit/738815ea8b4818e3e931cf6b56a27f63a3a2db21))


### Miscellaneous Chores {/* #miscellaneous-chores-71 */}

* remove python example ([c034887](https://github.com/equinor/ecalc/commit/c034887f940098e402bd7e754d9db36bed04a249))
* update dependecies - sre ([#622](https://github.com/equinor/ecalc/issues/622)) ([b4928ee](https://github.com/equinor/ecalc/commit/b4928ee5aefbdc0da8b5aae7a463600e27e0b4e3))


### Code Refactoring {/* #code-refactoring-45 */}

* don't use dto in DirectExpressionConsumerFunction ([42b6774](https://github.com/equinor/ecalc/commit/42b67743a609b880a6662dc09a783b63a72e4431))
* into ChartCurve move ([89ec20d](https://github.com/equinor/ecalc/commit/89ec20d16ec257145bf08fbe77614031522e4a2b))
* move ChartAreaFlag ([433ef35](https://github.com/equinor/ecalc/commit/433ef35c9fe0dbb41b2107ecdbf322d7319c0af3))
* move ComponentType to common ([8dbd146](https://github.com/equinor/ecalc/commit/8dbd146154ecbbdeb40ce7e536b3885d66812ef7))
* move compressor charts into common ([de98661](https://github.com/equinor/ecalc/commit/de986611a7d52ab1bdcb3fdcebf2a839c312e618))
* move compressor charts into common ([e871bb8](https://github.com/equinor/ecalc/commit/e871bb8ed5c18ad207fb62d880ad4c4da49b1d0f))
* move consumption type to common ([3aec497](https://github.com/equinor/ecalc/commit/3aec49774ae216df8e33b621597c85a3de764996))
* move enums/types ([e3135f6](https://github.com/equinor/ecalc/commit/e3135f65c1ea0d7e6edad1ac913703a0ca19ce54))
* move VariablesMap ([1a1e2a2](https://github.com/equinor/ecalc/commit/1a1e2a2623615923f755d64da7ebc9b87e709c6e))
* remove dto module imports ([b61d56e](https://github.com/equinor/ecalc/commit/b61d56ecf9beeb383186abf188269eef44e837f9))
* remove unnecessary validation ([4c5af25](https://github.com/equinor/ecalc/commit/4c5af250a6f5dc6b7bfeae23b2b7a7f202a0e5c0))
* remove unused properties ([7659111](https://github.com/equinor/ecalc/commit/7659111bf33de89a02a5ef59ccce05fe84285c08))
* rename dto charts ([64b2d00](https://github.com/equinor/ecalc/commit/64b2d001ab73b1e420fc7857039da57d32c4118c))
* time series collection, resource handling ([cf80ce8](https://github.com/equinor/ecalc/commit/cf80ce87979c600adc7bc342f85b1f7612d28ea2))
* use yaml objects in mapper ([ef21d6f](https://github.com/equinor/ecalc/commit/ef21d6fa273344f7faebcaf9f5f300ad1774417e))

## [8.22.0](https://github.com/equinor/ecalc/compare/v8.21.0...v8.22.0) (2024-09-19) {/* #8220-2024-09-19 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-7 */}

* Validation is more strict than before.

### Features {/* #features-16 */}

* validate yaml model ([ad95222](https://github.com/equinor/ecalc/commit/ad95222e9562ce27bade2dab478258cd3d1e8e09))


### Bug Fixes {/* #bug-fixes-52 */}

* avoid RuamelYamlModel becoming an abstract class ([d0548e7](https://github.com/equinor/ecalc/commit/d0548e7c40d9a6cd52e82d82d07c608f3f120ba6))
* unexpected keyword argument ([4797d46](https://github.com/equinor/ecalc/commit/4797d46da7b771908334a25f4c4029e0c9078615))


### Documentation {/* #documentation-25 */}

* improve documentation around PRESSURE_CONTROL ([#610](https://github.com/equinor/ecalc/issues/610)) ([94dbce9](https://github.com/equinor/ecalc/commit/94dbce94c227a7f853b154758369412a970d9eb0))
* Moved YAML Keywords from level 2 to level 1 section new ([#575](https://github.com/equinor/ecalc/issues/575)) ([145deab](https://github.com/equinor/ecalc/commit/145deab43cce2a233db9b8f9deba27a690251587))
* swap order of migration guides ([#571](https://github.com/equinor/ecalc/issues/571)) ([b1d4e88](https://github.com/equinor/ecalc/commit/b1d4e889e678844b9cb512e5d67d635857924c43))
* update changelogs ([#587](https://github.com/equinor/ecalc/issues/587)) ([0537ce4](https://github.com/equinor/ecalc/commit/0537ce4b4621806857f8d7461dd7b14b53579f3e))
* update notebooks with poetry instructions ([9cfcd47](https://github.com/equinor/ecalc/commit/9cfcd47bfa989cb1cd8ae4dfd9298aceb6be8538))


### Miscellaneous Chores {/* #miscellaneous-chores-72 */}

* add .vscode to gitignore under IDE section ([#593](https://github.com/equinor/ecalc/issues/593)) ([4766fe7](https://github.com/equinor/ecalc/commit/4766fe7f719b1c645e4d2521d5de0f0702ca7a52))
* **cli:** make mypy understand frequency type ([b784f30](https://github.com/equinor/ecalc/commit/b784f309854b11876710a56731f007daa75c5398))
* fix failing test ([9ef52d3](https://github.com/equinor/ecalc/commit/9ef52d3796e55423970a5467bb718d942ba7822c))
* spelling ([9a67f53](https://github.com/equinor/ecalc/commit/9a67f53c4591ea0a5cf03774171dc5a13159b3b1))
* update changelog with fix in isvalid for compressor stages ([#591](https://github.com/equinor/ecalc/issues/591)) ([e924f5f](https://github.com/equinor/ecalc/commit/e924f5fa22e8ad38ffff0d1a61bb2a8fd9532d50))
* update dependencies ([#584](https://github.com/equinor/ecalc/issues/584)) ([63839b6](https://github.com/equinor/ecalc/commit/63839b6d3c85d5cef4712c91c449ff779ce4e413))
* update deps week 38 ([#616](https://github.com/equinor/ecalc/issues/616)) ([fe3a72c](https://github.com/equinor/ecalc/commit/fe3a72cc3f0f8d49c6c2f1721c6d78994aa5b991))
* update poetry ([cb2d954](https://github.com/equinor/ecalc/commit/cb2d954c2760dd3ab2ba4e3eb1fbd7f44a144869))
* update pre-commit hooks ([4254094](https://github.com/equinor/ecalc/commit/4254094702f6f3841d020f36c4e34f39da10b26f))
* upgrade dependencies ([#595](https://github.com/equinor/ecalc/issues/595)) ([11e5e4e](https://github.com/equinor/ecalc/commit/11e5e4eaa587a9054be007dec4959b913326922d))
* upgrade deps ([#606](https://github.com/equinor/ecalc/issues/606)) ([e24df7e](https://github.com/equinor/ecalc/commit/e24df7e77f2eb64f19f9dac301d2844ad7aba996))


### Code Refactoring {/* #code-refactoring-46 */}

* add inlet/outlet stream also for compressor train results ([#590](https://github.com/equinor/ecalc/issues/590)) ([c27e5bd](https://github.com/equinor/ecalc/commit/c27e5bd5b817ff651ce3d4a5e643a389a0a18383))
* avoid using dtos in core ([a3683c1](https://github.com/equinor/ecalc/commit/a3683c19b7fb8b8bff2ccb1ded11533ace70e26a))
* introduce resource protocol ([dac5789](https://github.com/equinor/ecalc/commit/dac57898b2d347acc97a1548b5bcd038bfa506d1))
* move target pressure status from stages to compressor train ([#589](https://github.com/equinor/ecalc/issues/589)) ([098cfa9](https://github.com/equinor/ecalc/commit/098cfa989ab92da7c451823b103ba5f12c5980da))
* remove pressure before choking ([#609](https://github.com/equinor/ecalc/issues/609)) ([02f9099](https://github.com/equinor/ecalc/commit/02f909921eed4f3b9ba8c26bbc71a48bcb0eb265))
* return compressor stage result when only stage is calculated for simplified train ([#592](https://github.com/equinor/ecalc/issues/592)) ([9ef52d3](https://github.com/equinor/ecalc/commit/9ef52d3796e55423970a5467bb718d942ba7822c))
* yaml model class and reader ([50f41ab](https://github.com/equinor/ecalc/commit/50f41abf59ccb37783b3765f556dc9f51f755bbd))


### Continuous Integration {/* #continuous-integration-18 */}

* cache pre-commit ([5448149](https://github.com/equinor/ecalc/commit/5448149369f71ed28b2449d8184b5a2aa547f4d8))

## [8.21.0](https://github.com/equinor/ecalc/compare/v8.20.0...v8.21.0) (2024-08-26) {/* #8210-2024-08-26 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-8 */}

* do not allow pressure drop ahead of stage for simplified trains ([#570](https://github.com/equinor/ecalc/issues/570))
* do not allow control margin for simplified variable speed train ([#569](https://github.com/equinor/ecalc/issues/569))
* do not allow 0 efficiency in input chart ([#565](https://github.com/equinor/ecalc/issues/565))

### Bug Fixes {/* #bug-fixes-53 */}

* typo get timesteps docstring ([#562](https://github.com/equinor/ecalc/issues/562)) ([9b31d60](https://github.com/equinor/ecalc/commit/9b31d604c917f106601bc9c2dbc8acc7c0091771))


### Documentation {/* #documentation-26 */}

* update broken links and rename files ([#573](https://github.com/equinor/ecalc/issues/573)) ([090edbe](https://github.com/equinor/ecalc/commit/090edbee98ee2fca2002c05ac2a36c93507cd5d2))
* update changelog manually for 8.19 ([#564](https://github.com/equinor/ecalc/issues/564)) ([971b4b3](https://github.com/equinor/ecalc/commit/971b4b3027a9c703906e0b3fa18a0964006baabc))


### Miscellaneous Chores {/* #miscellaneous-chores-73 */}

* do not allow 0 efficiency in input chart ([#565](https://github.com/equinor/ecalc/issues/565)) ([a38bb28](https://github.com/equinor/ecalc/commit/a38bb28f33ba55dcf2048b5490d67de989d9debe))
* do not allow control margin for simplified variable speed train ([#569](https://github.com/equinor/ecalc/issues/569)) ([82d7e58](https://github.com/equinor/ecalc/commit/82d7e58d276b359e4a9e462e280ed39e0b43441d))
* do not allow pressure drop ahead of stage for simplified trains ([#570](https://github.com/equinor/ecalc/issues/570)) ([06ef021](https://github.com/equinor/ecalc/commit/06ef021491c43c31e487da37415037186cc65332))
* make sure that pressure calculation tolerances are the same at different places in the code ([#532](https://github.com/equinor/ecalc/issues/532)) ([736984d](https://github.com/equinor/ecalc/commit/736984d590f1c9d713b68559ced9c1ccf9056c90))
* ruff manual fixes ([d02b41b](https://github.com/equinor/ecalc/commit/d02b41b0413ee6b66ae42c7f4a8a111e22ff5439))
* run ruff on all files ([d5ea430](https://github.com/equinor/ecalc/commit/d5ea430d1dcbed9ecf07deaf675a0332c9fb5eec))
* run ruff-format all files ([6880e12](https://github.com/equinor/ecalc/commit/6880e12c5e993637b2a985f8f04eb41301f917b7))
* update dependencies through devcalc ([6243717](https://github.com/equinor/ecalc/commit/62437171f02d49333fe96f740085a3ade2abbddf))
* update ruff and replace black ([a2a3e03](https://github.com/equinor/ecalc/commit/a2a3e035645fcdbc9dbbefa2b9a715579717485c))

## [8.20.0](https://github.com/equinor/ecalc/compare/v8.19.0...v8.20.0) (2024-08-07) {/* #8200-2024-08-07 */}


### Bug Fixes {/* #bug-fixes-54 */}

* read requested pressures in compressor system ([#557](https://github.com/equinor/ecalc/issues/557)) ([8117014](https://github.com/equinor/ecalc/commit/811701428d1927b00480519ee7e3273de84753ce))


### Miscellaneous Chores {/* #miscellaneous-chores-74 */}

* update deps ([#560](https://github.com/equinor/ecalc/issues/560)) ([6035a1d](https://github.com/equinor/ecalc/commit/6035a1df1b8472731f62a1eb1dde36918ddcf4b8))

## [8.19.0](https://github.com/equinor/ecalc/compare/v8.18.1...v8.19.0) (2024-07-31) {/* #8190-2024-07-31 */}


### Features {/* #features-17 */}

* implement adjustment factors for genset ([#555](https://github.com/equinor/ecalc/issues/555)) ([4c84931](https://github.com/equinor/ecalc/commit/4c8493185440c837248daf998801ef1434298b44))


### Bug Fixes {/* #bug-fixes-55 */}

* error message for compressor model in turbine ([8b57915](https://github.com/equinor/ecalc/commit/8b579155917cefc2cda1e5d0860d06ae00c233cd))
* pass enum value to literal string type ([212b01f](https://github.com/equinor/ecalc/commit/212b01fc57759bce9a88ee4da30b8575494171ad))


### Miscellaneous Chores {/* #miscellaneous-chores-75 */}

* do not allow multiple energy model types ([#554](https://github.com/equinor/ecalc/issues/554)) ([ca823bd](https://github.com/equinor/ecalc/commit/ca823bde67bdfbb1f21a604147d01948745020a9))
* improve error message for extra pfs columns ([#541](https://github.com/equinor/ecalc/issues/541)) ([13bac91](https://github.com/equinor/ecalc/commit/13bac91fdc2c1603e77242f05f49e8eb19bc491b))
* update dependencies ([#556](https://github.com/equinor/ecalc/issues/556)) ([c04c6bf](https://github.com/equinor/ecalc/commit/c04c6bf6273c9f067f733a4a6e3adf7f9a2ceba7))
* update pdoc to 14.5.1 ([#544](https://github.com/equinor/ecalc/issues/544)) ([28ba930](https://github.com/equinor/ecalc/commit/28ba930cc66b81d2bf25e4dae41eb1044d055dd5))


### Code Refactoring {/* #code-refactoring-47 */}

* move asset result classes ([590d076](https://github.com/equinor/ecalc/commit/590d0762d15a4db846420cb4bbcc2a6891478069))
* move asset result generation ([1725d53](https://github.com/equinor/ecalc/commit/1725d53080ce3d0746a1362dbda346f6417b9f6f))
* remove double import ([60cf1c6](https://github.com/equinor/ecalc/commit/60cf1c6b10c2991bd2a73b4a5844db219a9816fc))
* reusable protocols for tabular data ([eda51f0](https://github.com/equinor/ecalc/commit/eda51f04d9ba8ee5d3ab653dcf2d917bd47adc41))

## [8.18.1](https://github.com/equinor/ecalc/compare/v8.18.0...v8.18.1) (2024-06-28) {/* #8181-2024-06-28 */}


### Features {/* #features-18 */}

* validate model references and types ([dd8d701](https://github.com/equinor/ecalc/commit/dd8d701a5ac546407e6dcd0549991c3c73dff106))


### Documentation {/* #documentation-27 */}

* wrong units venting emitters docs ([#537](https://github.com/equinor/ecalc/issues/537)) ([650a4a3](https://github.com/equinor/ecalc/commit/650a4a3a4fe776c5fd46ec98690d0a5603b995b3))


### Code Refactoring {/* #code-refactoring-48 */}

* add ModelReference type ([11cb65b](https://github.com/equinor/ecalc/commit/11cb65b26f70454dd16a52c8931c716e21532c38))

## [8.18.0](https://github.com/equinor/ecalc/compare/v8.17.0...v8.18.0) (2024-06-25) {/* #8180-2024-06-25 */}


### Features {/* #features-19 */}

* make version comparable ([8ea5b2f](https://github.com/equinor/ecalc/commit/8ea5b2f735d9a9a6755a5e8983a322036e62dc21))


### Bug Fixes {/* #bug-fixes-56 */}

* avoid usage of packaging ([4121f5b](https://github.com/equinor/ecalc/commit/4121f5b1c3d6cf44c29de3305cd6f369beb55ae5))
* **docs:** issue with anchor links in search ([70b4f8e](https://github.com/equinor/ecalc/commit/70b4f8ecce2002b8c85f6d818d1ebf55afc1e5d7))
* error message for new pfs columns ([#511](https://github.com/equinor/ecalc/issues/511)) ([7b4ea11](https://github.com/equinor/ecalc/commit/7b4ea1111fc0a6fd5f2f51861b8efb513df63d91))
* implement YamlModel specific errors ([f0c317a](https://github.com/equinor/ecalc/commit/f0c317a39d27066c6aafc003c673ab0a78bd8b73))


### Documentation {/* #documentation-28 */}

* change TURBINE_LOAD to TURBINE_LOADS ([#520](https://github.com/equinor/ecalc/issues/520)) ([9b2bf1e](https://github.com/equinor/ecalc/commit/9b2bf1ef6ea8952ace9eeca7dca087f4efe26a68))
* clean up documentation around compressor modelling including adding some missing keywords ([#528](https://github.com/equinor/ecalc/issues/528)) ([26d4aba](https://github.com/equinor/ecalc/commit/26d4aba00397fa6e1811d7e521418a55bcacd8e5))
* corrected the WATER_PROD rate to meet the max pump chart capacity ([#531](https://github.com/equinor/ecalc/issues/531)) ([0cfe517](https://github.com/equinor/ecalc/commit/0cfe517b849901169362b8383a20b4ed6618c0ae))
* update advanced model ([#522](https://github.com/equinor/ecalc/issues/522)) ([e8d4b34](https://github.com/equinor/ecalc/commit/e8d4b341003db3dc5331894150705c3913d2c6e5))
* update changelog and migration guide ([#509](https://github.com/equinor/ecalc/issues/509)) ([e5311d1](https://github.com/equinor/ecalc/commit/e5311d1b776186f04fa8d354859b96c06e0863c7))
* update documentation about fluid models adding missing yaml keywords ([#524](https://github.com/equinor/ecalc/issues/524)) ([8bd68a1](https://github.com/equinor/ecalc/commit/8bd68a1e2a73ebc27221d6521fbe221e97d9389d))
* update drogon to use input files ([#530](https://github.com/equinor/ecalc/issues/530)) ([b6d632e](https://github.com/equinor/ecalc/commit/b6d632ec2adf176f09193b833a286451ae2295aa))


### Miscellaneous Chores {/* #miscellaneous-chores-76 */}

* align cli validation for power from shore ([#513](https://github.com/equinor/ecalc/issues/513)) ([94e46b8](https://github.com/equinor/ecalc/commit/94e46b8a3d4bd08c624cc1bbb1e1c962f4bbd52c))
* codeowners for changelog ([#514](https://github.com/equinor/ecalc/issues/514)) ([f835d20](https://github.com/equinor/ecalc/commit/f835d205109eadadf2abe6466116766b40a14f1f))
* improve error messages for invalid characters in variables names ([#536](https://github.com/equinor/ecalc/issues/536)) ([325bfec](https://github.com/equinor/ecalc/commit/325bfec9aec994e68219fecd3be8061c8b019fd0))
* make sure all time series are resampled ([#533](https://github.com/equinor/ecalc/issues/533)) ([9684fe5](https://github.com/equinor/ecalc/commit/9684fe51bb43e4fac08a4919b780666c30b0c60f))
* move exporter tests ([5df5f36](https://github.com/equinor/ecalc/commit/5df5f361261bd776d81daa7e99952e3cb73f1035))
* refine unit format alignment ([#506](https://github.com/equinor/ecalc/issues/506)) ([ca14c22](https://github.com/equinor/ecalc/commit/ca14c220363c18a5eb74800185f53224eb6469f9))
* update dependencies ([f6c2ac4](https://github.com/equinor/ecalc/commit/f6c2ac4fc7877cabc152ef1d4a91d2370428d62f))
* upgrade dependencies ([#529](https://github.com/equinor/ecalc/issues/529)) ([5416871](https://github.com/equinor/ecalc/commit/5416871c379aa44b1e89f1a869495c275b542662))


### Code Refactoring {/* #code-refactoring-49 */}

* move tabular exceptions into tabular domain ([4922989](https://github.com/equinor/ecalc/commit/492298964bb075dee70967491930affdf02afafd))
* remove AssetTSVPrognosis ([c2d9dc9](https://github.com/equinor/ecalc/commit/c2d9dc90a202d388f097d844169e3f426bb6043e))
* remove result from generator ([9a2f9a9](https://github.com/equinor/ecalc/commit/9a2f9a9c643b2d4936986663dadb38c61643027a))
* remove unnecessary id for column ([30dfe19](https://github.com/equinor/ecalc/commit/30dfe1927220c099f99ab0e582a81ef0ea2673f3))
* separate formatter from exporter ([2cc9c8f](https://github.com/equinor/ecalc/commit/2cc9c8f4012d4ef60210e7981c1e7403751fe927))

## [8.17.0](https://github.com/equinor/ecalc/compare/v8.16.0...v8.17.0) (2024-06-04) {/* #8170-2024-06-04 */}


### Miscellaneous Chores {/* #miscellaneous-chores-77 */}

* add support to manually create prereleases ([#501](https://github.com/equinor/ecalc/issues/501)) ([6a1afa3](https://github.com/equinor/ecalc/commit/6a1afa3c69865a816264d27f6272e08456ec0661))
* **docs:** update documentation ([9cf339b](https://github.com/equinor/ecalc/commit/9cf339b6335b7146f44c27a1268f5ac198b850be))
* fix katex equations ([d19b75e](https://github.com/equinor/ecalc/commit/d19b75e2e929b4984b17540d0bc164a1d7222799))
* improve error message for missing header in input csv files ([#498](https://github.com/equinor/ecalc/issues/498)) ([b146eb4](https://github.com/equinor/ecalc/commit/b146eb41828475e0e07786ddfd021dd95da6ec01))
* make prerelease behave differently ([#503](https://github.com/equinor/ecalc/issues/503)) ([f234f8e](https://github.com/equinor/ecalc/commit/f234f8ed9f8f1da26349563bb342e3a8d1bbf239))
* make prerelease behave differently with input vars ([#504](https://github.com/equinor/ecalc/issues/504)) ([ca27794](https://github.com/equinor/ecalc/commit/ca277940d06bc57e5967cfe2de104a1c20172e3c))

## [8.16.0](https://github.com/equinor/ecalc/compare/v8.15.0...v8.16.0) (2024-05-31) {/* #8160-2024-05-31 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-9 */}

* New unit-format for venting emitters, aligned to what is used in other parts of yaml-file. ECALC-1059

### Features {/* #features-20 */}

* add eletrical- and mechanical power to asset ([#479](https://github.com/equinor/ecalc/issues/479)) ([464047f](https://github.com/equinor/ecalc/commit/464047f4e315c126a8c27c3b5714ba88d4dead64))


### Bug Fixes {/* #bug-fixes-57 */}

* detect duplicate keys in yaml file and raise error ([#438](https://github.com/equinor/ecalc/issues/438)) ([cfeb006](https://github.com/equinor/ecalc/commit/cfeb006d2c6a8095eb3a5aee8f546c53f81f3cfa))
* do not allow for negative recirculation if rate is above max flow rate for a compressor chart ([#403](https://github.com/equinor/ecalc/issues/403)) ([86bf31e](https://github.com/equinor/ecalc/commit/86bf31e8f08dcd1fd60e3dd543a804ed1debe92d))
* ensure regularity is evaluated for all installations when only venting emitters ([#468](https://github.com/equinor/ecalc/issues/468)) ([0e6b248](https://github.com/equinor/ecalc/commit/0e6b2489c97878a848a486faabfa07895d1483ab))
* error when only venting emitters are specified for an installation ([#449](https://github.com/equinor/ecalc/issues/449)) ([017560d](https://github.com/equinor/ecalc/commit/017560db79c7f3c858b16eccbf19f23eeaddc98c))
* max power from shore values ([#490](https://github.com/equinor/ecalc/issues/490)) ([1c7a4a1](https://github.com/equinor/ecalc/commit/1c7a4a1c2186bf65c74488ef9c4b68c7d41ea124))
* use custom type pydantic class to wrap ndarray and avoid validation problem ([#487](https://github.com/equinor/ecalc/issues/487)) ([ab2877e](https://github.com/equinor/ecalc/commit/ab2877ecf68802b436347ed4295bedc9fc9cb705))
* wrong unit max power from shore ([#491](https://github.com/equinor/ecalc/issues/491)) ([f881335](https://github.com/equinor/ecalc/commit/f881335e3b1e10c984227eea0a91c076a2736ea2))


### Documentation {/* #documentation-29 */}

* added keyword MAXIMUM_POWER in eCalc YAML keyword list. ([#391](https://github.com/equinor/ecalc/issues/391)) ([1322d2b](https://github.com/equinor/ecalc/commit/1322d2b2c84b1f43aafafd62e1bb3d3783d408ba))
* change changelog order ([0bf6fe6](https://github.com/equinor/ecalc/commit/0bf6fe62ddb707a169941438d97ecc44e5a46c40))
* dummy change to docs ([ae0347c](https://github.com/equinor/ecalc/commit/ae0347c04931a49fedcf649ed3789f99cd4d3e7c))
* fix typo ([#451](https://github.com/equinor/ecalc/issues/451)) ([1c6550d](https://github.com/equinor/ecalc/commit/1c6550da951e2ca02b627c4f4dfd6ea9c84bc54b))
* fix typo ([#454](https://github.com/equinor/ecalc/issues/454)) ([f7caf31](https://github.com/equinor/ecalc/commit/f7caf3133f06bd9f469ffd21c391a42ad0613f25))
* fix typo ([#455](https://github.com/equinor/ecalc/issues/455)) ([5ef2087](https://github.com/equinor/ecalc/commit/5ef208796639d1cf9f24df915746db84ed1d678c))
* fix typo ([#456](https://github.com/equinor/ecalc/issues/456)) ([da59577](https://github.com/equinor/ecalc/commit/da595773fe84c8635f4d9c06338148157e4c1f38))
* load examples from file ([0dc526d](https://github.com/equinor/ecalc/commit/0dc526d3b8e5a7acf905b6e595ac4b21104f25ed))
* update changelog with fix for max usage from shore ([#494](https://github.com/equinor/ecalc/issues/494)) ([747839b](https://github.com/equinor/ecalc/commit/747839bf10ec64691a08a8bf6c6f80e932302053))
* update docs, changelog and migration guide ([#441](https://github.com/equinor/ecalc/issues/441)) ([74b7524](https://github.com/equinor/ecalc/commit/74b752444de1af8660fe3d8a32e53f6ae944aef5))
* Update VENTING_EMITTERS.md ([#447](https://github.com/equinor/ecalc/issues/447)) ([c9b89b5](https://github.com/equinor/ecalc/commit/c9b89b57d55e36426c713c87bf08339e88ba4d7d))


### Miscellaneous Chores {/* #miscellaneous-chores-78 */}

* add deploy for jira tracking ([6681607](https://github.com/equinor/ecalc/commit/6681607d0a3c0dfdae0af34d45fee37ef55804c7))
* add support for pandas v2 ([#481](https://github.com/equinor/ecalc/issues/481)) ([6d0e68f](https://github.com/equinor/ecalc/commit/6d0e68f6c68c0d7dceaadc424f6f68030540a2cf))
* add test ([cfeb006](https://github.com/equinor/ecalc/commit/cfeb006d2c6a8095eb3a5aee8f546c53f81f3cfa))
* align format of units ([#495](https://github.com/equinor/ecalc/issues/495)) ([ab43bd7](https://github.com/equinor/ecalc/commit/ab43bd7136628b14ba0bf09d8e189b964ed65d16))
* change volume-unit venting emitters ([#442](https://github.com/equinor/ecalc/issues/442)) ([06f85e8](https://github.com/equinor/ecalc/commit/06f85e8755f966e0a6beae58bf78bd0e0a8d5e07))
* create jira release ([f5c8e55](https://github.com/equinor/ecalc/commit/f5c8e55a2a7730a1fe178f4a9b46b050020fd3de))
* **deps:** bump actions/cache from 4.0.0 to 4.0.2 ([d7a3427](https://github.com/equinor/ecalc/commit/d7a34274cecfe4763951302837089e81c9fdb213))
* **docs:** update dependencies ([3428d34](https://github.com/equinor/ecalc/commit/3428d34fdcccf13ee8588fdaf4aa09e0cf6096a5))
* include jira info in pr template ([fed28a6](https://github.com/equinor/ecalc/commit/fed28a6a6053bfb3d1b3a97cc1843cd1e8f99213))
* Make sure we remember chores for changes ([a017352](https://github.com/equinor/ecalc/commit/a0173526c61dbfc7bd0a05a2f2199a9191d72f78))
* make sure we support python 3.8 to 3.11 ([#475](https://github.com/equinor/ecalc/issues/475)) ([2e26ce1](https://github.com/equinor/ecalc/commit/2e26ce184dbacaa5b18e0d3499a847cb0ecec541))
* make venting emitters emission names case insensitive ([#473](https://github.com/equinor/ecalc/issues/473)) ([1c390a6](https://github.com/equinor/ecalc/commit/1c390a62baaa26dc7ceabbf69f6c473d0cdf6822))
* update changelog ([cfeb006](https://github.com/equinor/ecalc/commit/cfeb006d2c6a8095eb3a5aee8f546c53f81f3cfa))
* update dependencies ([#459](https://github.com/equinor/ecalc/issues/459)) ([eb5d75c](https://github.com/equinor/ecalc/commit/eb5d75cf6af9d6fece317b9aac887f724d09744c))
* update jira automation script ([8d8e1cc](https://github.com/equinor/ecalc/commit/8d8e1cc77685fb3a7d16d17f9087fef6b680f770))
* update jira automation script ([b17e67c](https://github.com/equinor/ecalc/commit/b17e67c479fc46b5c24c25744917dfd5e7320acf))
* update jira release automation ([84754db](https://github.com/equinor/ecalc/commit/84754dbee7c521b2ea6e6b651ccebbb1ba9a0fbe))
* update trigger for jira automation ([cf8f5e0](https://github.com/equinor/ecalc/commit/cf8f5e00d16a1a3542d6d848ddb071d2d25e000f))
* update typer ([d01a55e](https://github.com/equinor/ecalc/commit/d01a55eba902b3362199d194e30f1e1b03f6bb4d)), closes [#483](https://github.com/equinor/ecalc/issues/483)
* update yaml oil type venting emitter ([#448](https://github.com/equinor/ecalc/issues/448)) ([7997813](https://github.com/equinor/ecalc/commit/7997813d07f094a2539ae3655779940deb239f85))


### Continuous Integration {/* #continuous-integration-19 */}

* **docs:** fix environment ([a6c60fa](https://github.com/equinor/ecalc/commit/a6c60fa0c6d6aec2d2d1d05ae935c7c44def3685))
* **docs:** set deploy environment for easier tracking ([150a41a](https://github.com/equinor/ecalc/commit/150a41aaa1239c5a723e709e5f5e37931997e2b0))

## [8.15.0](https://github.com/equinor/ecalc/compare/v8.14.0...v8.15.0) (2024-04-19) {/* #8150-2024-04-19 */}


### Bug Fixes {/* #bug-fixes-58 */}

* add volume query for venting emitters oil type ([8cca29a](https://github.com/equinor/ecalc/commit/8cca29a3ec49ba16915ea86ce8c030f879750242))


### Miscellaneous Chores {/* #miscellaneous-chores-79 */}

* check that the emitter type is oil_volume ([1f9e00b](https://github.com/equinor/ecalc/commit/1f9e00b8f6504832f785be3dbda7eeedc15bbab7))

## [8.14.0](https://github.com/equinor/ecalc/compare/v8.13.0...v8.14.0) (2024-04-18) {/* #8140-2024-04-18 */}


### Features {/* #features-21 */}

* new PfS columns ([#429](https://github.com/equinor/ecalc/issues/429)) ([a6b198e](https://github.com/equinor/ecalc/commit/a6b198efa45a6caf7464d2d1dc0d2509d5d76541))


### Miscellaneous Chores {/* #miscellaneous-chores-80 */}

* update libeCalc deps for 8.14 release ([#436](https://github.com/equinor/ecalc/issues/436)) ([3184a30](https://github.com/equinor/ecalc/commit/3184a30decb1299a3fe80760d81933b43fa5fef0))

## [8.13.0](https://github.com/equinor/ecalc/compare/v8.12.0...v8.13.0) (2024-04-15) {/* #8130-2024-04-15 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-10 */}

* add type and multiple emissions for venting emitters ([#424](https://github.com/equinor/ecalc/issues/424))

### Bug Fixes {/* #bug-fixes-59 */}

* a few things that were left out when the failure_status were refactored ([#432](https://github.com/equinor/ecalc/issues/432)) ([1e4acce](https://github.com/equinor/ecalc/commit/1e4acced3c41b628b133811c345a5488e5eeea8d))


### Documentation {/* #documentation-30 */}

* add changelog for 8.12 release ([effaf85](https://github.com/equinor/ecalc/commit/effaf851241fa9a88143b8187767a6faeb6fd316))
* correct links for LOAD and FUELRATE keywords ([#428](https://github.com/equinor/ecalc/issues/428)) ([1df541a](https://github.com/equinor/ecalc/commit/1df541ae858104f23814c7c495fddb177f9c5e54))
* update changelog and migration guide for v8.4 ([#430](https://github.com/equinor/ecalc/issues/430)) ([5f74621](https://github.com/equinor/ecalc/commit/5f7462190a4311db941fb44506228571363a56d5))


### Miscellaneous Chores {/* #miscellaneous-chores-81 */}

* add type and multiple emissions for venting emitters ([#424](https://github.com/equinor/ecalc/issues/424)) ([4603dc4](https://github.com/equinor/ecalc/commit/4603dc4a6940661ca8c5d14778c1cdf65a941f76))
* update documentation to reflect that None is not a valid choice for pressure control ([#427](https://github.com/equinor/ecalc/issues/427)) ([6ff1f2a](https://github.com/equinor/ecalc/commit/6ff1f2a63632c66df49781ea0060f8b487ae20e5))


### Tests {/* #tests-15 */}

* add test for total power ([#433](https://github.com/equinor/ecalc/issues/433)) ([a79e44e](https://github.com/equinor/ecalc/commit/a79e44e3bbdaf5b72d539ea491f8414599c37b3c))

## [8.12.0](https://github.com/equinor/ecalc/compare/v8.11.0...v8.12.0) (2024-04-04) {/* #8120-2024-04-04 */}


### Features {/* #features-22 */}

* add control margin to single speed compressor charts ([#418](https://github.com/equinor/ecalc/issues/418)) ([472e592](https://github.com/equinor/ecalc/commit/472e592774e41bfab23754738f3290ca142caebe))


### Bug Fixes {/* #bug-fixes-60 */}

* issue with invalid dates in temporal model ([dc33776](https://github.com/equinor/ecalc/commit/dc33776bb8d5a052be1405d92186be9559751a0b))
* maximum rate for simplified compressor train ([#421](https://github.com/equinor/ecalc/issues/421)) ([18235d5](https://github.com/equinor/ecalc/commit/18235d58f7d4f6e881b577019fac82fb0b5edc29))
* support control margin for single speed compressor stage ([d0bebd5](https://github.com/equinor/ecalc/commit/d0bebd5b691474359e4ae89c877e54070f56c2d6))
* use yaml expression type for installation ([#412](https://github.com/equinor/ecalc/issues/412)) ([4a2bdf9](https://github.com/equinor/ecalc/commit/4a2bdf9c3cc1c28bdddc33886cbed9cb42f948b1))
* variables validation ([7a66d54](https://github.com/equinor/ecalc/commit/7a66d54cac2a73b42f5c671f976090cd79195bbb))


### Documentation {/* #documentation-31 */}

* update control margin keyword ([472e592](https://github.com/equinor/ecalc/commit/472e592774e41bfab23754738f3290ca142caebe))


### Miscellaneous Chores {/* #miscellaneous-chores-82 */}

* update failing tests ([952309a](https://github.com/equinor/ecalc/commit/952309a318802abea1496d74573419accfa6f0d0))
* update NeqSim to 2.5.21 ([#422](https://github.com/equinor/ecalc/issues/422)) ([9f73552](https://github.com/equinor/ecalc/commit/9f73552b088e3447b7951c2009e5d5f4436b4313))
* update snapshots ([952309a](https://github.com/equinor/ecalc/commit/952309a318802abea1496d74573419accfa6f0d0))
* update snapshots ([18235d5](https://github.com/equinor/ecalc/commit/18235d58f7d4f6e881b577019fac82fb0b5edc29))


### Code Refactoring {/* #code-refactoring-50 */}

* make calculations inside single speed compressor train point in time ([952309a](https://github.com/equinor/ecalc/commit/952309a318802abea1496d74573419accfa6f0d0))
* reference parameter first for delta profile ([#416](https://github.com/equinor/ecalc/issues/416)) ([73f6175](https://github.com/equinor/ecalc/commit/73f6175d4837498d837d61db0cbbce627bdaf4a7))
* set target pressures in compressor train and compressor stage models for failure status evaluations ([#415](https://github.com/equinor/ecalc/issues/415)) ([952309a](https://github.com/equinor/ecalc/commit/952309a318802abea1496d74573419accfa6f0d0))

## [8.11.0](https://github.com/equinor/ecalc/compare/v8.10.0...v8.11.0) (2024-03-18) {/* #8110-2024-03-18 */}


### Features {/* #features-23 */}

* add file context to model validation error ([#401](https://github.com/equinor/ecalc/issues/401)) ([0a75da4](https://github.com/equinor/ecalc/commit/0a75da425eacf4f7770e50b50c970fa3720375ee))
* check that file exist when validating yaml for run ([#388](https://github.com/equinor/ecalc/issues/388)) ([441722f](https://github.com/equinor/ecalc/commit/441722f9e8d86b4a48c1191a413f931e336d6ff7))
* validate expression reference tokens ([#404](https://github.com/equinor/ecalc/issues/404)) ([2af9d13](https://github.com/equinor/ecalc/commit/2af9d1332864b3e3bf17f84bd980b8bd436e7c7a))


### Bug Fixes {/* #bug-fixes-61 */}

* add control margin to compressor stage validation ([#405](https://github.com/equinor/ecalc/issues/405)) ([0f1e6f8](https://github.com/equinor/ecalc/commit/0f1e6f8af15208ce613f9d39fe1de4f8edd9e72f))


### Documentation {/* #documentation-32 */}

* fix latest release in changelog ([#393](https://github.com/equinor/ecalc/issues/393)) ([317c958](https://github.com/equinor/ecalc/commit/317c9585b0257aca7057f173b87aed2388ee939f))
* move next changelog into release ([#395](https://github.com/equinor/ecalc/issues/395)) ([82b892c](https://github.com/equinor/ecalc/commit/82b892c1d9792ef8259f1cff12585c53287d4afe))
* remove latest tag on v8.7 ([#394](https://github.com/equinor/ecalc/issues/394)) ([55da754](https://github.com/equinor/ecalc/commit/55da75468ffc15d0de63618f9a446a11fc022f5f))


### Miscellaneous Chores {/* #miscellaneous-chores-83 */}

* allow venting emitters without fuelconsumers ([#392](https://github.com/equinor/ecalc/issues/392)) ([f75f18f](https://github.com/equinor/ecalc/commit/f75f18fede56c7b5ace8aad0273c1ba22c9d2e2a))
* also rounding of results for show command, cache and after resampling ([4b04729](https://github.com/equinor/ecalc/commit/4b04729bcf073e17be57ce4b920d480762eb819b))
* fix failing tests ([4b04729](https://github.com/equinor/ecalc/commit/4b04729bcf073e17be57ce4b920d480762eb819b))
* sum and split electrical and mechanical power ([#406](https://github.com/equinor/ecalc/issues/406)) ([86754cc](https://github.com/equinor/ecalc/commit/86754cc534b222cd761b19c04eb0de6deef26402))
* switch license to LGPLv3 ([424635e](https://github.com/equinor/ecalc/commit/424635e3456e00ef180492852fdd97f1b26938c4))
* update contribution docs ([b428c03](https://github.com/equinor/ecalc/commit/b428c034870ec0c8bc3b9994e8639f393fc76962))
* update snapshots ([4b04729](https://github.com/equinor/ecalc/commit/4b04729bcf073e17be57ce4b920d480762eb819b))
* upgrade dependencies ([#410](https://github.com/equinor/ecalc/issues/410)) ([016c0bd](https://github.com/equinor/ecalc/commit/016c0bd838f90f2066cc1d1ab12717957d83609e))
* upgrade node to 18 for codespace ([#399](https://github.com/equinor/ecalc/issues/399)) ([14c1793](https://github.com/equinor/ecalc/commit/14c17933b5c7b85bbfed2b5404721078268b6ff0))


### Code Refactoring {/* #code-refactoring-51 */}

* all rounding of numers to a given precision is now performed after all calculations are finished ([#400](https://github.com/equinor/ecalc/issues/400)) ([4b04729](https://github.com/equinor/ecalc/commit/4b04729bcf073e17be57ce4b920d480762eb819b))
* move rounding to result objects ([#402](https://github.com/equinor/ecalc/issues/402)) ([383e7f6](https://github.com/equinor/ecalc/commit/383e7f662fec3ae37c66214e2170a20cfd770c07))
* remove unnecessary collection handling in expression ([#390](https://github.com/equinor/ecalc/issues/390)) ([650aa74](https://github.com/equinor/ecalc/commit/650aa74c04a83798c36cb40d8e696e5992789fd6))

## [8.10.0](https://github.com/equinor/ecalc/compare/v8.9.0...v8.10.0) (2024-02-16) {/* #8100-2024-02-16 */}


### Bug Fixes {/* #bug-fixes-62 */}

* add name constraints to yaml classes ([#358](https://github.com/equinor/ecalc/issues/358)) ([f586181](https://github.com/equinor/ecalc/commit/f586181dd980b964f305fe4fa0e1b6c74512e593))
* add pydantic ndarray type ([d005ed4](https://github.com/equinor/ecalc/commit/d005ed4af198d39bf504832a1f3f31dc3cffe1d0))
* convert numpy to python ([2be1736](https://github.com/equinor/ecalc/commit/2be17363b6c7b788ef3ac25d02b6209b6d7fe062))
* custom date format in json ([#359](https://github.com/equinor/ecalc/issues/359)) ([d62e650](https://github.com/equinor/ecalc/commit/d62e6501fdf87f88a470ee6b61c2e66988b7ba68))
* error when creating references ([ed1060e](https://github.com/equinor/ecalc/commit/ed1060e2b5a8ab48274a7743f4691980d7480040))
* expression error messages ([#361](https://github.com/equinor/ecalc/issues/361)) ([6a62db5](https://github.com/equinor/ecalc/commit/6a62db5456ac9d61ca1de165ed389905249163a9))
* generate schema for energy usage models ([c448942](https://github.com/equinor/ecalc/commit/c448942f3113815f24244647b74c5fa667ca8578))
* generate schema for models and generator set model ([b87fd2f](https://github.com/equinor/ecalc/commit/b87fd2f2d78fa36388ccbfbe9565669bd73519fa))
* get_max_rate for single speed train ([00cd9c5](https://github.com/equinor/ecalc/commit/00cd9c575a18ec5d94b1e5df21ab8fdf575bcb1c))
* get_max_rate for variable speed train with and without multiple streams and pressures ([#374](https://github.com/equinor/ecalc/issues/374)) ([00cd9c5](https://github.com/equinor/ecalc/commit/00cd9c575a18ec5d94b1e5df21ab8fdf575bcb1c))
* issue with TimeSeriesBoolean becoming float ([3622927](https://github.com/equinor/ecalc/commit/3622927e0defc0b33b0f15a55d09be284d767363))
* **libecalc:** handle dict, list and expression when parsing expression ([1b2ee32](https://github.com/equinor/ecalc/commit/1b2ee3266bfd818305c6b3ec6bf244084bfcf14c))
* **libecalc:** init pydantic v2 update ([158b90d](https://github.com/equinor/ecalc/commit/158b90d9550d40ae478bf3a7ad3b0177d6a85714))
* **libecalc:** optional pressure control ([42cedb7](https://github.com/equinor/ecalc/commit/42cedb7c407589d7ac17b22e003ffd9ce4795ddb))
* **libecalc:** pydantic models not automatically parsed/converted ([af68417](https://github.com/equinor/ecalc/commit/af684173e4b1bbd06d04352a15272ab8b8da1e7b))
* **libecalc:** results serialization and parsing ([44b3f57](https://github.com/equinor/ecalc/commit/44b3f5770a310e5cc8e16bff66bf3b8eda75d19b))
* **libecalc:** tests ([edc9c4c](https://github.com/equinor/ecalc/commit/edc9c4c990f3cbb6fea346dfb99c6a004b1a44a0))
* **libecalc:** update pydantic ([1ab5105](https://github.com/equinor/ecalc/commit/1ab51053d18eb9d3524c8e6c784cdc138714d249))
* none to nan conversion ([e8b720a](https://github.com/equinor/ecalc/commit/e8b720a1478d0f537ae33c47bb7ac0515938e1a2))
* remove deprecated validator ([9765874](https://github.com/equinor/ecalc/commit/976587460e561bd9e3aa7ff47ce192990bcaf945))
* remove generate_json_schemas function ([#382](https://github.com/equinor/ecalc/issues/382)) ([cf5a16d](https://github.com/equinor/ecalc/commit/cf5a16d08a0c4fc0cbcdd14d25dd2ff6f0cb7b7c))
* resample method for TimeSeriesBoolean ([#349](https://github.com/equinor/ecalc/issues/349)) ([8feaf6c](https://github.com/equinor/ecalc/commit/8feaf6c95f58e36b8dbe5b9440738d818d3441a6))
* use discriminated union ([d66fed3](https://github.com/equinor/ecalc/commit/d66fed3dea423dc4658b4fa4c7a52ed68fbe4ab3))
* use EcalcError and provide context ([975d3b1](https://github.com/equinor/ecalc/commit/975d3b1b6c6214f963a7e9e55cf8539c4e3886b4))
* validation using yaml classes ([#377](https://github.com/equinor/ecalc/issues/377)) ([66aada1](https://github.com/equinor/ecalc/commit/66aada1de1204465c762f8f789d30219516e9a80))
* yaml models schema ([b5d3451](https://github.com/equinor/ecalc/commit/b5d3451a32939e06dfca9185cb084abd30b5ea99))


### Documentation {/* #documentation-33 */}

* fix broken links ([ab80399](https://github.com/equinor/ecalc/commit/ab803992709ca571be41e94badf9f841f462e307))
* fixed the Error in Simple model example in eCalc Docs, variable name started from salt_water to sea_water in full eCalc YAML model ([#369](https://github.com/equinor/ecalc/issues/369)) ([2961d2f](https://github.com/equinor/ecalc/commit/2961d2f0cde2d7d1cd152c84b4bc7ac769b1d75b))
* remove subgraph markdown styling ([3632fbd](https://github.com/equinor/ecalc/commit/3632fbddb6049d5ca148f0c8023d8a1d4ee3b343))
* remove v2 expectations ([#386](https://github.com/equinor/ecalc/issues/386)) ([0595fbd](https://github.com/equinor/ecalc/commit/0595fbd3af6999988d7b07ad9c92279153278fc7))
* The new update of Drogon eCalc model with a single speed pump ([#241](https://github.com/equinor/ecalc/issues/241)) ([a22ffe8](https://github.com/equinor/ecalc/commit/a22ffe891c6d96600ab1e73e0d64898ac3443225))
* update description of control mechanisms in a variable speed compressor chart ([#291](https://github.com/equinor/ecalc/issues/291)) ([67c3476](https://github.com/equinor/ecalc/commit/67c34763499616dfa1131daf54a2da7da51b7917))
* update info about time series ([#352](https://github.com/equinor/ecalc/issues/352)) ([aff50d7](https://github.com/equinor/ecalc/commit/aff50d7e9526b3303aa48648520ae795f68cdc38))
* update migration guide venting emitters ([#337](https://github.com/equinor/ecalc/issues/337)) ([551e1e1](https://github.com/equinor/ecalc/commit/551e1e1e5cfb93b608f280299bb34c37b7f8fb29))
* Wrong_category_for_directly_driven_compressor_in_simple_model_example_in_eCalc_Docs ([#368](https://github.com/equinor/ecalc/issues/368)) ([e01080b](https://github.com/equinor/ecalc/commit/e01080be6f144a80f7191a91d05913197f436f91))


### Miscellaneous Chores {/* #miscellaneous-chores-84 */}

* **deps:** bump actions/cache from 3.3.2 to 4.0.0 ([#351](https://github.com/equinor/ecalc/issues/351)) ([6c824ea](https://github.com/equinor/ecalc/commit/6c824ea831d78d68e54fc2402943767afa687b64))
* **deps:** bump actions/setup-python from 4 to 5 ([#313](https://github.com/equinor/ecalc/issues/313)) ([a9cca9e](https://github.com/equinor/ecalc/commit/a9cca9e2560723fa76551d9ddd40e8a67ccf691c))
* **docs:** fix mermaid diagrams ([d405717](https://github.com/equinor/ecalc/commit/d405717bd8e5c34ae825ab3c2139c638ecce0e56))
* **docs:** update docusaurus to v3 ([8065c52](https://github.com/equinor/ecalc/commit/8065c520a3756f79c33448e8f6ed10d8d7a2f67d))
* **docs:** update node in ci ([625772d](https://github.com/equinor/ecalc/commit/625772d0392ef8f922666191927c28c15b18847c))
* **docs:** use node 20 ([#367](https://github.com/equinor/ecalc/issues/367)) ([7557811](https://github.com/equinor/ecalc/commit/75578110c9dd271195c2602d63889d407177b8e1))
* document _type_handler ([82769a0](https://github.com/equinor/ecalc/commit/82769a0a75d4c4af55872b85b411fbc5948ef411))
* fix formatting ([185f624](https://github.com/equinor/ecalc/commit/185f6248db22a7a6a1d2345b8ef0df230fc4a624))
* fix typing for charts ([f6a58a2](https://github.com/equinor/ecalc/commit/f6a58a26e00d60bf1669ff80aadee05ce68126aa))
* improve error message when unknown model type ([#380](https://github.com/equinor/ecalc/issues/380)) ([d6686fa](https://github.com/equinor/ecalc/commit/d6686fa6b71a735ef17eec52577e0c5a87a3828d))
* remove deprecated json_encoders ([#384](https://github.com/equinor/ecalc/issues/384)) ([885efee](https://github.com/equinor/ecalc/commit/885efeea13bb4098d77ef39f49b7bc48a58879e2))
* remove deprecated min_items,max_items ([d457c2d](https://github.com/equinor/ecalc/commit/d457c2d2c4bd3292f36691c009e737b806be2fea))
* remove deprecated usage of dict,copy ([#381](https://github.com/equinor/ecalc/issues/381)) ([3a19620](https://github.com/equinor/ecalc/commit/3a19620b2cd16ff6638b9ee34b4568bd7686ede7))
* remove pydantic.v1 import ([#364](https://github.com/equinor/ecalc/issues/364)) ([6d1a127](https://github.com/equinor/ecalc/commit/6d1a127db84ebf2d8a70e3495c339b34a3c90fd8))
* remove unused method ([#357](https://github.com/equinor/ecalc/issues/357)) ([5a4021d](https://github.com/equinor/ecalc/commit/5a4021d2cb31141723f3b963b57bae6373e202dd))
* skip date format test temporarily ([b3a073b](https://github.com/equinor/ecalc/commit/b3a073bb232a9791f65e5922b32f422131d7d025))
* update dependencies ([#362](https://github.com/equinor/ecalc/issues/362)) ([b373726](https://github.com/equinor/ecalc/commit/b3737269826cf94cfdd850cd161e03360d4894c6))
* update dependencies ([#373](https://github.com/equinor/ecalc/issues/373)) ([a35c604](https://github.com/equinor/ecalc/commit/a35c604ce88399b5235300a42b0563d54386dba1))
* update neqsim to 2.5.16 ([#341](https://github.com/equinor/ecalc/issues/341)) ([950b0fd](https://github.com/equinor/ecalc/commit/950b0fd941a22fa64dd1ed2fc948333c387258d4))
* update snapshot for failing test ([#387](https://github.com/equinor/ecalc/issues/387)) ([a135a97](https://github.com/equinor/ecalc/commit/a135a977b226fd1d68e3c8a490ef35e1650235e5))
* update snapshots ([5c1c98c](https://github.com/equinor/ecalc/commit/5c1c98c2e1822ef9618d0c7c8f6cb21b02bff04e))
* use field_validator ([1756aac](https://github.com/equinor/ecalc/commit/1756aacff551ab4983c02d9b17cd22e894780a0a))


### Code Refactoring {/* #code-refactoring-52 */}

* allow str in resource stream ([#371](https://github.com/equinor/ecalc/issues/371)) ([fe9f3f2](https://github.com/equinor/ecalc/commit/fe9f3f2008ee32f2a9614d4c88966e4c5e4831f6))
* remove inheritance of CompressorTrainResult ([3ab8964](https://github.com/equinor/ecalc/commit/3ab8964acdc8ef1238bd2be91a866f692115a1f0))
* remove need for id on components etc ([#347](https://github.com/equinor/ecalc/issues/347)) ([f9e32ae](https://github.com/equinor/ecalc/commit/f9e32aeb1fbcbba1d7ee56bdb5767ccc7c2e3f14))


### Tests {/* #tests-16 */}

* add test for yaml validation errors ([#378](https://github.com/equinor/ecalc/issues/378)) ([e5a0772](https://github.com/equinor/ecalc/commit/e5a0772e0b0b01cc4229b211bea929d6ef1b885b))

## [8.9.0](https://github.com/equinor/ecalc/compare/v8.8.0...v8.9.0) (2024-01-11) {/* #890-2024-01-11 */}


### Bug Fixes {/* #bug-fixes-63 */}

* don't run pdoc on application module ([abbb704](https://github.com/equinor/ecalc/commit/abbb704d00def3149db3ae9d6e0e8932f655c740))


### Documentation {/* #documentation-34 */}

* maximum pressure ratio per stage in docs ([#338](https://github.com/equinor/ecalc/issues/338)) ([261749f](https://github.com/equinor/ecalc/commit/261749f34c3e1955ac9d66d6b33f63bef431f984))
* remove docstring for number of compressors ([#339](https://github.com/equinor/ecalc/issues/339)) ([be148ba](https://github.com/equinor/ecalc/commit/be148baea2312778df4d9b5b373cb4044d8b9e1d))
* update migration guide economics ([#335](https://github.com/equinor/ecalc/issues/335)) ([c4b50d6](https://github.com/equinor/ecalc/commit/c4b50d6243acd52b5cc9deb80cdc94b061776417))


### Miscellaneous Chores {/* #miscellaneous-chores-85 */}

* upgrade deps ([#343](https://github.com/equinor/ecalc/issues/343)) ([b183db7](https://github.com/equinor/ecalc/commit/b183db7864e62cd83fa2c3622ee66d60f78cedfd))


### Code Refactoring {/* #code-refactoring-53 */}

* move energy calculator to application ([78b601f](https://github.com/equinor/ecalc/commit/78b601ffb6f34d577ce214c8e01a0f40a0f627fe))
* move graph results ([b44f8c8](https://github.com/equinor/ecalc/commit/b44f8c8b28ca15f085c25de4574cad8958e0c813))
* rename file ([59be317](https://github.com/equinor/ecalc/commit/59be31741903845388068cfbadc23b39cb48b35b))

## [8.8.0](https://github.com/equinor/ecalc/compare/v8.7.0...v8.8.0) (2023-12-27) {/* #880-2023-12-27 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-11 */}

* include direct emitter results in ltp export ([#305](https://github.com/equinor/ecalc/issues/305))

### Features {/* #features-24 */}

* add emitter rate type to venting emitters ([#312](https://github.com/equinor/ecalc/issues/312)) ([d6e16fa](https://github.com/equinor/ecalc/commit/d6e16faa341a8517c82f4295c1fc92014b0a9b92))


### Bug Fixes {/* #bug-fixes-64 */}

* correct changelog for venting emitters ([#324](https://github.com/equinor/ecalc/issues/324)) ([eff911e](https://github.com/equinor/ecalc/commit/eff911ea8064fb22d96e31ca3302da792bc5f6b3))
* correct fallback to pydantic v1 ([#332](https://github.com/equinor/ecalc/issues/332)) ([4f89e48](https://github.com/equinor/ecalc/commit/4f89e48e60de0f5ecd79244021c31a77285a2fc9))
* include direct emitter results in ltp export ([#305](https://github.com/equinor/ecalc/issues/305)) ([f6b6371](https://github.com/equinor/ecalc/commit/f6b63715ddb1d1794274515edf87bb8dbb422203))
* remove interpolation method ([#321](https://github.com/equinor/ecalc/issues/321)) ([d125552](https://github.com/equinor/ecalc/commit/d1255527c7b715569fe503db6eae9f008bc0c8f1))
* support mismatching timesteps in ltp delta profile ([#319](https://github.com/equinor/ecalc/issues/319)) ([32f0289](https://github.com/equinor/ecalc/commit/32f02890f53c0a58aecf988cca41c8ffef25d33f))


### Documentation {/* #documentation-35 */}

* remove costs mentioned in docs ([#322](https://github.com/equinor/ecalc/issues/322)) ([ee03965](https://github.com/equinor/ecalc/commit/ee0396544ce07410bfbaa89af23fe1a3337d477c))
* remove reference to fuel price- and tax in drogon example ([#323](https://github.com/equinor/ecalc/issues/323)) ([963d9ea](https://github.com/equinor/ecalc/commit/963d9ea858c6b39ca6d478def7a367fad1e3f69a))
* update docs for v8.8 release ([#334](https://github.com/equinor/ecalc/issues/334)) ([153f7c4](https://github.com/equinor/ecalc/commit/153f7c408d1ffb4adbf39a006faa3ee1417b90b0))
* update PR template with checkboxes for stuff we forget ([09f52bd](https://github.com/equinor/ecalc/commit/09f52bd08cae4bd7ccc4d6e173fb23917acf1bb5))


### Miscellaneous Chores {/* #miscellaneous-chores-86 */}

* add maximum_rate to CompressorModelResult ([#285](https://github.com/equinor/ecalc/issues/285)) ([2cb09e2](https://github.com/equinor/ecalc/commit/2cb09e20bec5c3031dfbff6042c93c749e97be23))
* change ltp-filter for oil loaded/stored ([#331](https://github.com/equinor/ecalc/issues/331)) ([3cfe808](https://github.com/equinor/ecalc/commit/3cfe8084979176ebdff8eeace12769fd9bb2b95b))
* define yaml classes for remaining elements in MODELS ([#307](https://github.com/equinor/ecalc/issues/307)) ([fedb807](https://github.com/equinor/ecalc/commit/fedb807c83a33190fe90862948a39fc8e3451ab0))
* **ecalc-neqsim-wrapper:** update to neqsim 2.5.9 ([#302](https://github.com/equinor/ecalc/issues/302)) ([28885f2](https://github.com/equinor/ecalc/commit/28885f292c745d1afaf1afb0014e6ad8244cbfd3))
* support pydantic v2 ([#326](https://github.com/equinor/ecalc/issues/326)) ([b1b4acf](https://github.com/equinor/ecalc/commit/b1b4acf1fd41b7a2c6c888af5ea46d89ddff9b34))
* update dependencies ([#315](https://github.com/equinor/ecalc/issues/315)) ([49a42de](https://github.com/equinor/ecalc/commit/49a42deac51fe25ca8ed8188ef01285ca4069c67))
* update dependencies ([#333](https://github.com/equinor/ecalc/issues/333)) ([0b027ef](https://github.com/equinor/ecalc/commit/0b027ef27e2e0f17f0da970ec3ed2d32ca3cc7b6))
* update pydantic ([#327](https://github.com/equinor/ecalc/issues/327)) ([4a32519](https://github.com/equinor/ecalc/commit/4a325192ab3a81d0bfea4bb5d76db2346200b1c4))
* update snapshot ([2cb09e2](https://github.com/equinor/ecalc/commit/2cb09e20bec5c3031dfbff6042c93c749e97be23))


### Code Refactoring {/* #code-refactoring-54 */}

* move simple result to presentation ([#318](https://github.com/equinor/ecalc/issues/318)) ([e90a6eb](https://github.com/equinor/ecalc/commit/e90a6eb3fd79022bf6e963043d709a8cf61be0f7))
* use time series collection yaml classes ([#328](https://github.com/equinor/ecalc/issues/328)) ([c36f62b](https://github.com/equinor/ecalc/commit/c36f62be4cc788ee832974aa63692e3d7ae2cb8d))


### Tests {/* #tests-17 */}

* update tests with maximum rate ([2cb09e2](https://github.com/equinor/ecalc/commit/2cb09e20bec5c3031dfbff6042c93c749e97be23))


### Continuous Integration {/* #continuous-integration-20 */}

* add trufflehog pre-commit ([#320](https://github.com/equinor/ecalc/issues/320)) ([8459ca6](https://github.com/equinor/ecalc/commit/8459ca686fe97f0b2225984c703d8b6c778ea1ba))

## [8.7.0](https://github.com/equinor/ecalc/compare/v8.6.0...v8.7.0) (2023-12-05) {/* #870-2023-12-05 */}


### Bug Fixes {/* #bug-fixes-65 */}

* bug in compressor with turbine models with multiple streams and only one date ([#296](https://github.com/equinor/ecalc/issues/296)) ([8c2c786](https://github.com/equinor/ecalc/commit/8c2c786f93f0cec9cebb92ee02ac94080b7becb5))
* deep copy when aggregating model results ([#311](https://github.com/equinor/ecalc/issues/311)) ([53c8df4](https://github.com/equinor/ecalc/commit/53c8df4af5105ad7b91439c76a05b2bb32aee4bb))
* do not merge model results ([#304](https://github.com/equinor/ecalc/issues/304)) ([34cebc4](https://github.com/equinor/ecalc/commit/34cebc4551ab1aa3d3e1b6bdabf681e7abd4f306))
* error message when model/facility input does not exist ([4437032](https://github.com/equinor/ecalc/commit/4437032bd59ca1708376303b78e7778143f58e1d))


### Documentation {/* #documentation-36 */}

* update documentation with info about direct emitters name change ([#310](https://github.com/equinor/ecalc/issues/310)) ([990f3c2](https://github.com/equinor/ecalc/commit/990f3c2c932c0be9189828b3dae6b4034105574e))


### Miscellaneous Chores {/* #miscellaneous-chores-87 */}

* fix typo ([#293](https://github.com/equinor/ecalc/issues/293)) ([6489971](https://github.com/equinor/ecalc/commit/648997109e48e77727f511567af0bbd3a53d8cca))


### Code Refactoring {/* #code-refactoring-55 */}

* change emission rate type to calendar day ([#300](https://github.com/equinor/ecalc/issues/300)) ([f8e5052](https://github.com/equinor/ecalc/commit/f8e5052d19088bb709d48d6563962e5f98d358d2))
* change name from direct to venting emitter ([#303](https://github.com/equinor/ecalc/issues/303)) ([8d03822](https://github.com/equinor/ecalc/commit/8d038221c88946730e3badbcc4a4c9ab4d082c16))
* remove duplicated function ([ba48dcd](https://github.com/equinor/ecalc/commit/ba48dcd4d858bcaacdd183636157fe9c0eeaef61))


### Continuous Integration {/* #continuous-integration-21 */}

* skip spellchecking changelog ([#294](https://github.com/equinor/ecalc/issues/294)) ([9329ae2](https://github.com/equinor/ecalc/commit/9329ae28acbc4673260e8f80f45037ab7949598d))

## [8.7.0](https://github.com/equinor/ecalc/compare/v8.6.0...v8.7.0) {/* #870 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-12 */}

* Change name from `DIRECT_EMITTERS` to `VENTING_EMITTERS` in input Yaml-file ([#303](https://github.com/equinor/ecalc/pull/303))

## [8.6.0](https://github.com/equinor/ecalc/compare/v8.5.0...v8.6.0) (2023-11-21) {/* #860-2023-11-21 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-13 */}

* remove economy from ecalc ([#282](https://github.com/equinor/ecalc/issues/282))
* graph.components and graph.get_component renamed to nodes and get_node
* add type to consumers in system
* change name from DIRECT_EMITTERS to VENTING_EMITTERS in input Yaml-file ([#303](https://github.com/equinor/ecalc/pull/303))

### Features {/* #features-25 */}

* expose yaml variables ([1fe9dd0](https://github.com/equinor/ecalc/commit/1fe9dd0e3ceae658afaba24a2b18b91b3a11da43))
* include rate type in header for csv export ([#279](https://github.com/equinor/ecalc/issues/279)) ([5edd0cc](https://github.com/equinor/ecalc/commit/5edd0ccff2b2f1dbfe746a666266b59c714a5eef))
* support bfs_tree in graph ([a4fff16](https://github.com/equinor/ecalc/commit/a4fff168dfa32d04588bb7e3b71de8c12e9dd6d0))
* train v2 yaml and dto ([#272](https://github.com/equinor/ecalc/issues/272)) ([b0e3466](https://github.com/equinor/ecalc/commit/b0e346618bb3b39a186eb814dd40be2f7d905122))


### Bug Fixes {/* #bug-fixes-66 */}

* ensure that start date in global time vector is consistent with the requested output frequency ([#269](https://github.com/equinor/ecalc/issues/269)) ([e8ef9b9](https://github.com/equinor/ecalc/commit/e8ef9b98901603c0a9e328c2c8923c5facca962c))
* make iteration loops for simplified train consistent ([#263](https://github.com/equinor/ecalc/issues/263)) ([b066c74](https://github.com/equinor/ecalc/commit/b066c74e41fcbb6c32e51781c0225490f61e9690))
* wrong handling of values and timesteps in temporal models ([#261](https://github.com/equinor/ecalc/issues/261)) ([4e20264](https://github.com/equinor/ecalc/commit/4e202648e6288508d67fee52c651d125166e68e7))


### Documentation {/* #documentation-37 */}

* update changelog ([#264](https://github.com/equinor/ecalc/issues/264)) ([22ef8f7](https://github.com/equinor/ecalc/commit/22ef8f7ca2a1e1800050c8f55624677a2f282e43))


### Miscellaneous Chores {/* #miscellaneous-chores-88 */}

* add INVALID_INPUT and INVALID_MAX_RATE ([d651ed6](https://github.com/equinor/ecalc/commit/d651ed6822ba180ba4a490e1245a0f406cc64e43))
* add test of get_max_standard_rate for single speed compressor train ([d651ed6](https://github.com/equinor/ecalc/commit/d651ed6822ba180ba4a490e1245a0f406cc64e43))
* clean up common module ([#277](https://github.com/equinor/ecalc/issues/277)) ([e1959ab](https://github.com/equinor/ecalc/commit/e1959aba2a91c4abec2d820b6cb9378ac1dea281))
* extend tests of time series resampling ([e8ef9b9](https://github.com/equinor/ecalc/commit/e8ef9b98901603c0a9e328c2c8923c5facca962c))
* improve algorithm to generate generic variable speed compressor charts from input points ([#276](https://github.com/equinor/ecalc/issues/276)) ([b257567](https://github.com/equinor/ecalc/commit/b257567230000a92b5fcca8f8becdbcc4c880092))
* make sure no mismatch between timestamps and time series values ([#251](https://github.com/equinor/ecalc/issues/251)) ([ae6ade9](https://github.com/equinor/ecalc/commit/ae6ade9fafb9b0ccf2afec5e633c2190a2f1009b))
* only calculate max standard rate for time steps with valid model input ([#252](https://github.com/equinor/ecalc/issues/252)) ([d651ed6](https://github.com/equinor/ecalc/commit/d651ed6822ba180ba4a490e1245a0f406cc64e43))
* possibility to include start and end date in resampling ([e8ef9b9](https://github.com/equinor/ecalc/commit/e8ef9b98901603c0a9e328c2c8923c5facca962c))
* update changelog for v8.6 release ([#288](https://github.com/equinor/ecalc/issues/288)) ([af32274](https://github.com/equinor/ecalc/commit/af32274c17cb8a84895bf85c7b83360cd76bc533))
* update dependencies for new v8.6 release ([#289](https://github.com/equinor/ecalc/issues/289)) ([5a245a3](https://github.com/equinor/ecalc/commit/5a245a397761ed69c2ffab151a7a33567f3c7282))


### Code Refactoring {/* #code-refactoring-56 */}

* add option to skip header validation on resource files ([#260](https://github.com/equinor/ecalc/issues/260)) ([883b7e6](https://github.com/equinor/ecalc/commit/883b7e6888d5ff4ddca41cbeac0f7c7dd96e60a6))
* calculate timesteps separately ([#284](https://github.com/equinor/ecalc/issues/284)) ([bd9d684](https://github.com/equinor/ecalc/commit/bd9d684467698edbd88d7a089846310b3cea5ea4))
* collect results in priority optimizer ([16b9ccc](https://github.com/equinor/ecalc/commit/16b9ccc3687a6f2910c1df5602c82dd75706089b))
* common consumer system type ([fe09263](https://github.com/equinor/ecalc/commit/fe09263acaf8d3ea8518759e695d6f368dfb214a))
* common yaml system v2 class ([98198fc](https://github.com/equinor/ecalc/commit/98198fc7a19575f6b949527993999ae929a7590c))
* consistent naming of nodes in graph ([676c7b8](https://github.com/equinor/ecalc/commit/676c7b84f99e1ca79446321ab06eba43df36abef))
* generic graph class ([6f63e40](https://github.com/equinor/ecalc/commit/6f63e40af1b2f57380852ef6403b6f4ac2474d50))
* move into presentation layer ([#271](https://github.com/equinor/ecalc/issues/271)) ([52530e0](https://github.com/equinor/ecalc/commit/52530e0b72aa0f07de93b6c231798dd5c9a20eb4))
* remove economy from ecalc ([#282](https://github.com/equinor/ecalc/issues/282)) ([a50148c](https://github.com/equinor/ecalc/commit/a50148c8bce3bfdb491dbab65620ac964a80e65c))
* rename Stream to StreamConditions ([cf908ec](https://github.com/equinor/ecalc/commit/cf908ece731c6dcd2755ed6b08b8748cff5ac508))
* rename to component graph ([9629f22](https://github.com/equinor/ecalc/commit/9629f221a0370559a7b89bbede0b5576eb916c20))
* system v2 stream conditions format ([#257](https://github.com/equinor/ecalc/issues/257)) ([e228e8b](https://github.com/equinor/ecalc/commit/e228e8b1180a3dd22a408fa199e52797aef43fc6))
* use common consumer system dto class ([#267](https://github.com/equinor/ecalc/issues/267)) ([3c58b53](https://github.com/equinor/ecalc/commit/3c58b53e0731cbae9219bfb6eef96e5e5d4ea144))
* use PriorityOptimizer outside ConsumerSystem ([f1af9e6](https://github.com/equinor/ecalc/commit/f1af9e6c701d8899450aacaa94ba02071b032dc6))

## [8.5.0](https://github.com/equinor/ecalc/compare/v8.4.0...v8.5.0) (2023-10-30) {/* #850-2023-10-30 */}


### Features {/* #features-26 */}

* add pump results to system v2 ([8cf9e1b](https://github.com/equinor/ecalc/commit/8cf9e1b0d3ab8438291303663fc83092de1c808a))
* add stream conditions to compressor v2 ([#194](https://github.com/equinor/ecalc/issues/194)) ([232f83b](https://github.com/equinor/ecalc/commit/232f83bf91044b706ba4c7715ceddf71f9456644))
* multiple streams in system ([#242](https://github.com/equinor/ecalc/issues/242)) ([419c2e9](https://github.com/equinor/ecalc/commit/419c2e9cef6f6bb768b5e140a5092650cacd245b))
* support name for crossover streams ([#236](https://github.com/equinor/ecalc/issues/236)) ([c801f3f](https://github.com/equinor/ecalc/commit/c801f3f0fa4b967c15c5122ac8997695f38bae12))


### Bug Fixes {/* #bug-fixes-67 */}

* don't require HCEXPORT in editor ([#254](https://github.com/equinor/ecalc/issues/254)) ([e497245](https://github.com/equinor/ecalc/commit/e497245c9ec4e6d10e9def5999d24c5e0ba58134))
* ensure unique names in system v2 ([#238](https://github.com/equinor/ecalc/issues/238)) ([3634a9e](https://github.com/equinor/ecalc/commit/3634a9e1a4f2a4181ea1679fa1edcce0bb57a06e))
* rate when multiple streams model ([#214](https://github.com/equinor/ecalc/issues/214)) ([892720e](https://github.com/equinor/ecalc/commit/892720e781978be0210b7488ad6c68466db51700))
* set_regularity fixture ([#213](https://github.com/equinor/ecalc/issues/213)) ([e9ea04f](https://github.com/equinor/ecalc/commit/e9ea04f74c2262343fbde5d5aed46ffc15404e29))
* update ecalc validation for yaml file in web ([#243](https://github.com/equinor/ecalc/issues/243)) ([2981f2c](https://github.com/equinor/ecalc/commit/2981f2c71b7aba0271f72c8ec5f1d764a0d36387))
* use file reference instead of urls in docs ([#216](https://github.com/equinor/ecalc/issues/216)) ([35c4f68](https://github.com/equinor/ecalc/commit/35c4f6853c9452d1963daf321cce3e2ebe087f9e))
* wrong data for boilers and heaters in ltp-results ([#237](https://github.com/equinor/ecalc/issues/237)) ([851e831](https://github.com/equinor/ecalc/commit/851e83141c1971a8fc1fdec47e05b4e5a26d0861))


### Documentation {/* #documentation-38 */}

* add missing keywords surge control margin ([#239](https://github.com/equinor/ecalc/issues/239)) ([8b97673](https://github.com/equinor/ecalc/commit/8b97673b001231b6960bda817d50241135df65df))
* update changelog for upcoming release v8.4 ([#203](https://github.com/equinor/ecalc/issues/203)) ([66671e0](https://github.com/equinor/ecalc/commit/66671e07ce678f4444f6428b776b60c607d35957))


### Miscellaneous Chores {/* #miscellaneous-chores-89 */}

* add __init__ file to ecalc_cli ([af6bee9](https://github.com/equinor/ecalc/commit/af6bee96ae3ac69137f38117013a305f474acd87))
* add chart area flag to test of full recirculation ([0c45251](https://github.com/equinor/ecalc/commit/0c452515226beec76a4db3c674d4fa102771dbe7))
* add check for zero efficiency in stage ([3ea3035](https://github.com/equinor/ecalc/commit/3ea3035c659ee922a41c70b157f9d6a1a1f8214d))
* add dependabot actions monitoring ([#219](https://github.com/equinor/ecalc/issues/219)) ([d5f5dfd](https://github.com/equinor/ecalc/commit/d5f5dfd12103fb60104057fd2f3b5ce4484e3494))
* add ModelInputFailureStatus ([6b0c728](https://github.com/equinor/ecalc/commit/6b0c72875e667ca1abce5b9b1f2ef4a9548d0d1e))
* add NO_FLOW ChartAreaFlag ([0c45251](https://github.com/equinor/ecalc/commit/0c452515226beec76a4db3c674d4fa102771dbe7))
* add rate type to pump model result ([#209](https://github.com/equinor/ecalc/issues/209)) ([21deeb7](https://github.com/equinor/ecalc/commit/21deeb7a70cd64f47db87494314a0119ee4598d5))
* **cli:** add all energy usage models load_results test ([#220](https://github.com/equinor/ecalc/issues/220)) ([e09febb](https://github.com/equinor/ecalc/commit/e09febb517a62d27e2d794946d016f1ba0af8fd1))
* **deps:** bump actions/cache from 3.0.11 to 3.3.2 ([#223](https://github.com/equinor/ecalc/issues/223)) ([087867c](https://github.com/equinor/ecalc/commit/087867c19fc087702ae7829b3d6cddfc1ac62f9d))
* **deps:** bump actions/checkout from 2 to 4 ([#221](https://github.com/equinor/ecalc/issues/221)) ([bcc2f81](https://github.com/equinor/ecalc/commit/bcc2f81d9eed20f3021c1e13fead3f8c8d009267))
* **deps:** bump actions/setup-node from 3 to 4 ([cb7e816](https://github.com/equinor/ecalc/commit/cb7e816932e73d091cfa4211abe086620ab320fd))
* **deps:** bump snok/install-poetry from 1.3.3 to 1.3.4 ([#222](https://github.com/equinor/ecalc/issues/222)) ([80dab72](https://github.com/equinor/ecalc/commit/80dab720f352995121a1cd470e14eef9779a45fb))
* fix tests ([6b0c728](https://github.com/equinor/ecalc/commit/6b0c72875e667ca1abce5b9b1f2ef4a9548d0d1e))
* handle requested pressures correct for compressors without system ([#233](https://github.com/equinor/ecalc/issues/233)) ([445fc9d](https://github.com/equinor/ecalc/commit/445fc9d856db729181e48f04d58cf05d324a8c50))
* handle requested pressures for compressor systems ([#215](https://github.com/equinor/ecalc/issues/215)) ([6b05439](https://github.com/equinor/ecalc/commit/6b054390fe86fe5067a908854f0dd6d48ba114ff))
* more robust surge control margin calculation ([#229](https://github.com/equinor/ecalc/issues/229)) ([74b4e59](https://github.com/equinor/ecalc/commit/74b4e599ff2336567e7a86e57bb4287030ccea08))
* move feature experimental to main method for requested pressures ([#230](https://github.com/equinor/ecalc/issues/230)) ([00ad854](https://github.com/equinor/ecalc/commit/00ad854cc23822690e662338f6592142344a59f3))
* pre-commit ([a310df2](https://github.com/equinor/ecalc/commit/a310df21ebb9dc27e9999b577cc7ae7a106aa68c))
* show correct version ([#211](https://github.com/equinor/ecalc/issues/211)) ([f8de992](https://github.com/equinor/ecalc/commit/f8de992b6d2621a604f9b31b6eea0ff644df30dd))
* update dependencies ([#212](https://github.com/equinor/ecalc/issues/212)) ([c9b8506](https://github.com/equinor/ecalc/commit/c9b850672357fd48a0b1f40f5b429ae615fbd914))
* update dependencies ([#259](https://github.com/equinor/ecalc/issues/259)) ([e7f031f](https://github.com/equinor/ecalc/commit/e7f031f73dc3320352cd6087e32b281dbf01e6bc))
* update python deps ([#247](https://github.com/equinor/ecalc/issues/247)) ([514da16](https://github.com/equinor/ecalc/commit/514da161158200bc18a8963cb10be141c9847fb8))
* update system v2 tests to only use one crossover ([#205](https://github.com/equinor/ecalc/issues/205)) ([aa65163](https://github.com/equinor/ecalc/commit/aa6516367fd217b3868af2c1b56119ec548c77ad))
* update zero efficiency error message ([#258](https://github.com/equinor/ecalc/issues/258)) ([5be6fe4](https://github.com/equinor/ecalc/commit/5be6fe433791bee1f25dfcc265ffb94c87633836))
* upgrade packages ([#255](https://github.com/equinor/ecalc/issues/255)) ([035aad1](https://github.com/equinor/ecalc/commit/035aad15b41bb16676ec33d33dcb78d139e2bc6c))
* version must be updated in version.py ([63eb672](https://github.com/equinor/ecalc/commit/63eb672ff5a28c5c4b14294c8d9dcc38a3481089))
* warn user about full recirculation of fluids in a compressor stage in a multiple streams and pressures compressor train ([#196](https://github.com/equinor/ecalc/issues/196)) ([0c45251](https://github.com/equinor/ecalc/commit/0c452515226beec76a4db3c674d4fa102771dbe7))


### Code Refactoring {/* #code-refactoring-57 */}

* implement evaluate streams in models ([#232](https://github.com/equinor/ecalc/issues/232)) ([df6b6b0](https://github.com/equinor/ecalc/commit/df6b6b01099fe87738594544512c28d0bceb0d07))
* **libecalc.core:** stream as input ([#224](https://github.com/equinor/ecalc/issues/224)) ([e06f970](https://github.com/equinor/ecalc/commit/e06f970147e5539fa2c8db0ca53675d24c56ae33))
* move crossover to component_conditions for system v2 ([#204](https://github.com/equinor/ecalc/issues/204)) ([018b472](https://github.com/equinor/ecalc/commit/018b47291cbfd5b8b92bbff9c79846b32696d316))
* move RateType into common module ([#253](https://github.com/equinor/ecalc/issues/253)) ([c7f5a99](https://github.com/equinor/ecalc/commit/c7f5a9955c55fdc970f60b6aade8a0793acab27a))
* move validate operational conditions from compressor train, rename to validate model input ([#256](https://github.com/equinor/ecalc/issues/256)) ([6b0c728](https://github.com/equinor/ecalc/commit/6b0c72875e667ca1abce5b9b1f2ef4a9548d0d1e))
* remove regularity our of core/domain ([#246](https://github.com/equinor/ecalc/issues/246)) ([714888b](https://github.com/equinor/ecalc/commit/714888bfa69460174c1b3917470018e8e688b3e1))
* remove temporal operational settings system v2 ([#244](https://github.com/equinor/ecalc/issues/244)) ([a1d2ce6](https://github.com/equinor/ecalc/commit/a1d2ce62c4cfde50665bd1fdfa41402a64548672))
* rename streamCondition to stream ([32885b5](https://github.com/equinor/ecalc/commit/32885b5b054008cbfb682454daaa29d443fd561f))
* separate optimization from system ([#245](https://github.com/equinor/ecalc/issues/245)) ([b580e3d](https://github.com/equinor/ecalc/commit/b580e3d80ab5392410c438f6ff355fdf1326f121))
* use Graph object to build graph ([#250](https://github.com/equinor/ecalc/issues/250)) ([ce65dba](https://github.com/equinor/ecalc/commit/ce65dbad024fc9afae74a2c533767152ce2efa20))

## [8.4.0](https://github.com/equinor/ecalc/compare/v8.3.0...v8.4.0) (2023-09-25) {/* #840-2023-09-25 */}


### Features {/* #features-27 */}

* add compressor inlet- and outlet pressures to models/train level ([#152](https://github.com/equinor/ecalc/issues/152)) ([9b95ee5](https://github.com/equinor/ecalc/commit/9b95ee50fd78d77c59dfe2533c10dbcdc41461a7))
* add input compressor pressures to output ([#140](https://github.com/equinor/ecalc/issues/140)) ([74e3e56](https://github.com/equinor/ecalc/commit/74e3e5673bad36bf30d8b217609819a79d7e76bb))
* add support for system v2 in FDE ([e6d1f93](https://github.com/equinor/ecalc/commit/e6d1f938d62d68479835f90932bc09b49203a6c9))
* add support for temporal operational settings in v2 ([f2b217a](https://github.com/equinor/ecalc/commit/f2b217acaaf445df03fba077cd7407a4c37375d2))


### Bug Fixes {/* #bug-fixes-68 */}

* add system v2 subcomponents to components list ([b61a0fe](https://github.com/equinor/ecalc/commit/b61a0feba9d28c27992128a2e02262c58dedcbdb))
* add system v2 to generator set consumers ([#166](https://github.com/equinor/ecalc/issues/166)) ([d40558e](https://github.com/equinor/ecalc/commit/d40558eb0c727723ba1cf952dfbd58b73dca0cd0))
* avoid name conflicts with ecalc cli package ([#197](https://github.com/equinor/ecalc/issues/197)) ([140c448](https://github.com/equinor/ecalc/commit/140c4481b8a860b203b338b51a883c41bd6b4dc6))
* bug in asset_result_dto ([#170](https://github.com/equinor/ecalc/issues/170)) ([c45a7ac](https://github.com/equinor/ecalc/commit/c45a7acfb4bf3c89f8c89e71561a90e2831ccb17))
* correct type for total system rate in pump system v2 ([#167](https://github.com/equinor/ecalc/issues/167)) ([5559cdd](https://github.com/equinor/ecalc/commit/5559cdd478511b050a3f344da33110621f221b76))
* do not return actual rate in results for compressor sampled since it can not be calculated ([#190](https://github.com/equinor/ecalc/issues/190)) ([74fcfd8](https://github.com/equinor/ecalc/commit/74fcfd8ffc4835d6ddec442374f1389f24df66d7))
* expression type in system v2 ([5318fb5](https://github.com/equinor/ecalc/commit/5318fb536945cd2aeb82f03cb922fa1a4ed950e1))
* forbid extra attributes in TimeSeries ([#195](https://github.com/equinor/ecalc/issues/195)) ([24c27bb](https://github.com/equinor/ecalc/commit/24c27bb0d3f9ee5570dc76e6d6cf3a45bc006e27))
* full run with system v2 components ([#147](https://github.com/equinor/ecalc/issues/147)) ([2279ef4](https://github.com/equinor/ecalc/commit/2279ef430f04673bc91926316663cdbd97cfc61d))
* generate system v2 schema ([#161](https://github.com/equinor/ecalc/issues/161)) ([a27c392](https://github.com/equinor/ecalc/commit/a27c39253d91a3f1c7cc559164874c2d5f9443d3))
* handle all situations where zero mass rate is entering a compressor stage in a multiple streams compressor train ([#164](https://github.com/equinor/ecalc/issues/164)) ([ba9235e](https://github.com/equinor/ecalc/commit/ba9235efd01f8b6cfc1dd776f6355d076c3fb93b))
* handle dates in yaml correctly ([e9c28d0](https://github.com/equinor/ecalc/commit/e9c28d057413aa801ec9af86b89f3c4d5b3de8e5))
* issue with crossover rate calculation in system v2 ([#188](https://github.com/equinor/ecalc/issues/188)) ([623a1cf](https://github.com/equinor/ecalc/commit/623a1cfa1e9ee888d69543dc2050cf4c25945baf))
* make ecalc installable again ([58693de](https://github.com/equinor/ecalc/commit/58693debf2cdb774a7b9659214ba9aa9453af8d0))
* rate_type was snake_case in json output ([#172](https://github.com/equinor/ecalc/issues/172)) ([dc82a88](https://github.com/equinor/ecalc/commit/dc82a88930e158fc5b6a762cd1fe7d75534d86d7))
* requested pressures not always an attribute ([#155](https://github.com/equinor/ecalc/issues/155)) ([0078405](https://github.com/equinor/ecalc/commit/0078405e3ad2d254b320239fc8636c3c2bdfbebf))
* system v2 evaluation ([6494257](https://github.com/equinor/ecalc/commit/6494257c5d67f8a19582b2c152d73ec550289196))
* use results base ([#199](https://github.com/equinor/ecalc/issues/199)) ([cebde33](https://github.com/equinor/ecalc/commit/cebde330135210bcc25a5950a2416a8fcf747b09))
* wrongly accessed rate in pump system v2 ([56da4b2](https://github.com/equinor/ecalc/commit/56da4b2a07188200589795ab8a2e7f1ebfe3fe95))


### Documentation {/* #documentation-39 */}

* add further explanation to generic workflow ([ddcb462](https://github.com/equinor/ecalc/commit/ddcb462ba1eda072df2abfd40e95fa677832ef91))
* add generic workflow ([30553e0](https://github.com/equinor/ecalc/commit/30553e0e7282ef35e616d2f3629de57e104d7e42))
* add powerlossfactor in generic workflow ([3d152c8](https://github.com/equinor/ecalc/commit/3d152c880b9d8b33e3ac496ddc96eb2b2f588fb1))
* changelog v8.4 add input compressor pressures to output ([#150](https://github.com/equinor/ecalc/issues/150)) ([46e308f](https://github.com/equinor/ecalc/commit/46e308fba1c1f4001bd1eaa340880c8409c8841b))
* correct order of diagrams ([71a07f5](https://github.com/equinor/ecalc/commit/71a07f5315a28d053557db25209d543d4a570307))
* make mermaid diagram of workflow render correctly ([b1c5b23](https://github.com/equinor/ecalc/commit/b1c5b233907fa705832e55621e6917efb8620df7))
* make mermaid workflow diagram render correctly ([7a99b5b](https://github.com/equinor/ecalc/commit/7a99b5b062804b0f0661ac4d6a62f8d6f32a2fdb))
* update changelog for v8.3 ([b424176](https://github.com/equinor/ecalc/commit/b424176c1dad13f4a29ba7c84cc2354e37b75c2a))
* update workflow with comments ([a71abfe](https://github.com/equinor/ecalc/commit/a71abfe32f02a056a0253ec7e4596b0b10fb94b2))


### Miscellaneous Chores {/* #miscellaneous-chores-90 */}

* add pressure drop ahead of stage to inlet pressure before choking ([#146](https://github.com/equinor/ecalc/issues/146)) ([e5368de](https://github.com/equinor/ecalc/commit/e5368de941febf44f7e5e13c11b1fc3509c2e95d))
* add rate type to compressor model results and convert to time series ([#187](https://github.com/equinor/ecalc/issues/187)) ([c86bf3f](https://github.com/equinor/ecalc/commit/c86bf3f940224ca765f5705f10df676eb6e5d557))
* add validation for missing headers in csv resource file ([#191](https://github.com/equinor/ecalc/issues/191)) ([60e8403](https://github.com/equinor/ecalc/commit/60e84032d932deaf0591c6f5d5d68d70d23dc753))
* adding test of full recirculation in multiple streams compressor trains ([ba9235e](https://github.com/equinor/ecalc/commit/ba9235efd01f8b6cfc1dd776f6355d076c3fb93b))
* calculate correct standard condition density when mixing two streams ([ba9235e](https://github.com/equinor/ecalc/commit/ba9235efd01f8b6cfc1dd776f6355d076c3fb93b))
* clarify neqsim depenedency in ecalc ([#198](https://github.com/equinor/ecalc/issues/198)) ([d6635a9](https://github.com/equinor/ecalc/commit/d6635a988de18799563c09c51ae7f3f7944c8915))
* **docs:** fix equations showing twice ([#141](https://github.com/equinor/ecalc/issues/141)) ([2455e34](https://github.com/equinor/ecalc/commit/2455e34cbaf047bc416a287052c12d9fbbdc963e))
* enable mypy for cli ([#189](https://github.com/equinor/ecalc/issues/189)) ([da713fc](https://github.com/equinor/ecalc/commit/da713fcdac9d2c32ed6b60b788de31a765c1644a))
* fix spelling errors in changelog ([de3c2eb](https://github.com/equinor/ecalc/commit/de3c2eb0cf74068dd6c04e7710eaeb1d2dd27a77))
* remove unnecessary folders ([#186](https://github.com/equinor/ecalc/issues/186)) ([e861d87](https://github.com/equinor/ecalc/commit/e861d8782aa2d3280a7e3e5c24f757558e5656f5))
* rename conflicting file names ([#153](https://github.com/equinor/ecalc/issues/153)) ([654175e](https://github.com/equinor/ecalc/commit/654175e9be0e40b521c6c68871b8a0b85906605c))
* revert nan to num in expressions ([#202](https://github.com/equinor/ecalc/issues/202)) ([2f95c29](https://github.com/equinor/ecalc/commit/2f95c2966ebfc906ebeda2f12ad1fe72ec0a59b4))
* update archive ([#181](https://github.com/equinor/ecalc/issues/181)) ([03abf64](https://github.com/equinor/ecalc/commit/03abf64e9267374b8cd641c09d870631200a2ec5))
* update deps to latest ([0f30f49](https://github.com/equinor/ecalc/commit/0f30f49db6febd033cfd139727c85c31c4676fd2))


### Code Refactoring {/* #code-refactoring-58 */}

* change typ to rate_type for TimeSeriesRate ([#89](https://github.com/equinor/ecalc/issues/89)) ([8be87dd](https://github.com/equinor/ecalc/commit/8be87ddff732592e16ff337fe9927ead438d5928))
* generate asset/ecalc model schema ([#157](https://github.com/equinor/ecalc/issues/157)) ([6818848](https://github.com/equinor/ecalc/commit/6818848afa5f9c390d9214597b8ea938eeb43037))
* generate direct emitter schema ([#180](https://github.com/equinor/ecalc/issues/180)) ([924526a](https://github.com/equinor/ecalc/commit/924526ad7958cfce6e75aa43791224edbcf6db70))
* generate facility type schema ([#182](https://github.com/equinor/ecalc/issues/182)) ([9428979](https://github.com/equinor/ecalc/commit/942897921d8f38115878bdd95349c43c449240b7))
* generate fuel consumer schema ([#160](https://github.com/equinor/ecalc/issues/160)) ([9f580c1](https://github.com/equinor/ecalc/commit/9f580c16f6f25e22d30e8d36dd05536303ec6929))
* generate fuel types schema ([#179](https://github.com/equinor/ecalc/issues/179)) ([e17ef3b](https://github.com/equinor/ecalc/commit/e17ef3be779921e029db5c7ca10ed86a2e71f797))
* generate generator set schema ([#165](https://github.com/equinor/ecalc/issues/165)) ([ab25e05](https://github.com/equinor/ecalc/commit/ab25e055de634a4ecc59ae580834ee2e537fd991))
* generate installation schema ([#159](https://github.com/equinor/ecalc/issues/159)) ([030a44b](https://github.com/equinor/ecalc/commit/030a44baf61719a8de6ed48b772a47eccd7d923c))
* generate time series schema ([#176](https://github.com/equinor/ecalc/issues/176)) ([b02d68d](https://github.com/equinor/ecalc/commit/b02d68dbc615b9802c54d6e9806430aceee1b354))
* improve error message when wrong CURVE-keyword input to single speed compressor ([#173](https://github.com/equinor/ecalc/issues/173)) ([9502bcc](https://github.com/equinor/ecalc/commit/9502bcc8ee504d490e293f4bada839e96e011092))
* improve error message when wrong CURVES-keyword input to variable speed compressor ([#175](https://github.com/equinor/ecalc/issues/175)) ([714e867](https://github.com/equinor/ecalc/commit/714e867f7593527078480e4d9c7bca62da163d7a))
* merge functionality for results ([#193](https://github.com/equinor/ecalc/issues/193)) ([db1e9b1](https://github.com/equinor/ecalc/commit/db1e9b1d52d9dfce48d54dfa6cd77ac4a1bbf92f))
* move common properties for system v2 operational settings ([10b5e07](https://github.com/equinor/ecalc/commit/10b5e07915d52ce6b08f508dd87d31c4d8dc8778))
* move yaml system into package ([b477b15](https://github.com/equinor/ecalc/commit/b477b159cc60df96c5ec230cd8d8db519f721f85))
* remove condition and power_loss_factor from system v2 ([2507bb9](https://github.com/equinor/ecalc/commit/2507bb92730cd4e9b5bd35d2f7e429d493fb5478))
* remove rate_fractions from system v2 ([ba788fd](https://github.com/equinor/ecalc/commit/ba788fdd8dff754c3ca16315d098e00911d91fa0))
* use common Period,Periods classes ([76366ce](https://github.com/equinor/ecalc/commit/76366cec64da5c7585635db69adf457fbb36775e))
* use common to_camel_case function ([#171](https://github.com/equinor/ecalc/issues/171)) ([f5f0c2f](https://github.com/equinor/ecalc/commit/f5f0c2f8da6e07ad666f8fc203876eece646e6e8))
* use yaml prefix for yaml klasses/modules ([#174](https://github.com/equinor/ecalc/issues/174)) ([e91ac2a](https://github.com/equinor/ecalc/commit/e91ac2a77345556d8a53c10a4be049eb8ec2c7ce))

## [8.3.0](https://github.com/equinor/ecalc/compare/v8.2.2...v8.3.0) (2023-08-11) {/* #830-2023-08-11 */}


### ⚠ BREAKING CHANGES {/* #-breaking-changes-14 */}

* energy model type not allowed to change over time ([#131](https://github.com/equinor/ecalc/issues/131))

### Features {/* #features-28 */}

* output pump head to json-file ([#49](https://github.com/equinor/ecalc/issues/49)) ([60720f4](https://github.com/equinor/ecalc/commit/60720f429cb5da82cd839740eca8d3039c9d5969))


### Bug Fixes {/* #bug-fixes-69 */}

* avoid zero discharge pressure after validation of operational conditions ([830c75e](https://github.com/equinor/ecalc/commit/830c75e27a29549157658c606e618da381c24e81))
* bug fix to joining results from different temporal models with compressor train models having multiple inlet or outlet streams ([#63](https://github.com/equinor/ecalc/issues/63)) ([da3144a](https://github.com/equinor/ecalc/commit/da3144a0cbb3e6121809c8eeee86e62a2a3ed5e1))
* json schema accepts MAXIMUM_DISCHARGE_PRESSURE for single speed train ([#86](https://github.com/equinor/ecalc/issues/86)) ([a18de1e](https://github.com/equinor/ecalc/commit/a18de1eae60085211b640b67a4f372346382fdc8))
* json schema allow stages to have control_margin and control_margin_unit ([#90](https://github.com/equinor/ecalc/issues/90)) ([2415534](https://github.com/equinor/ecalc/commit/2415534053df4e50496fd2ae4504cff76ab14346))
* make apply_condition work for 2D numpy arrays also ([#78](https://github.com/equinor/ecalc/issues/78)) ([bce91cb](https://github.com/equinor/ecalc/commit/bce91cb0b6b821e1b1a579c40f19311e847577b3))
* make sure that suction pressure is less than or equal to discharge pressure for compressor train ([#104](https://github.com/equinor/ecalc/issues/104)) ([d218273](https://github.com/equinor/ecalc/commit/d2182730c2fdcd98e54fef8625cd289dc206b2bf))
* parse scientific notation numbers in expression ([#85](https://github.com/equinor/ecalc/issues/85)) ([fdf322b](https://github.com/equinor/ecalc/commit/fdf322bafa9a3379b6481e57ca1e761475f42b25))
* parse spaces as thousand separators from excel ([#107](https://github.com/equinor/ecalc/issues/107)) ([5a3bd6a](https://github.com/equinor/ecalc/commit/5a3bd6a2b8e85dcc248435b30677e278d64c7f93))
* pump results wrong when resampled ([#71](https://github.com/equinor/ecalc/issues/71)) ([daffdb3](https://github.com/equinor/ecalc/commit/daffdb3d969add106bbbfd782cfae418cfd8650d))
* resample emissions correctly to create valid json ([3c9b52e](https://github.com/equinor/ecalc/commit/3c9b52e40c1c88a11db3d088c0fbb320a4920daa))
* result of validation of operational conditions when rate is zero should always be valid ([9de403c](https://github.com/equinor/ecalc/commit/9de403c8b92895fafabea875d970fc1901a4ba89))
* validate time steps where rate is different from zero, not only when larger than zero ([6ce07c4](https://github.com/equinor/ecalc/commit/6ce07c41e82b397d9512566a42fd8fd2017c14d1))
* wrong standard_conditions_density when mixing two fluids ([a16a695](https://github.com/equinor/ecalc/commit/a16a695736125dc4b662ab31ab9a83186b14f369))


### Documentation {/* #documentation-40 */}

* fix generic compressor example ([38870a3](https://github.com/equinor/ecalc/commit/38870a3f735e7397502345dda69f646240328490))
* fix links ([#116](https://github.com/equinor/ecalc/issues/116)) ([62cadfc](https://github.com/equinor/ecalc/commit/62cadfcf581b101d7bb33b3772ffb65eefbf670b))
* how to migrate from 8.1 to 8.2 ([4d3be58](https://github.com/equinor/ecalc/commit/4d3be58f5af44cbdee4158017b163361371dc23c))
* remove unnecessary information from migration guide ([4730538](https://github.com/equinor/ecalc/commit/47305386db82d826245c67e6c10a8597a36bfc09))
* specify only gensets for boiler/heater ([#53](https://github.com/equinor/ecalc/issues/53)) ([2df3bdf](https://github.com/equinor/ecalc/commit/2df3bdf299bcb6cf47289259e4fedd21c2de141c))
* update changelog 8.2 with changes for ltp- and stp ([#43](https://github.com/equinor/ecalc/issues/43)) ([6fe4b77](https://github.com/equinor/ecalc/commit/6fe4b773a156d01eec67e8e70b764d4e18d374ce))
* update changelog for 8.2 ([3ccea74](https://github.com/equinor/ecalc/commit/3ccea743332f0d1950ff61ca6747bb507ea37bd4))
* update docs and changelog for energy models ([#133](https://github.com/equinor/ecalc/issues/133)) ([8f0d716](https://github.com/equinor/ecalc/commit/8f0d71633d80a99da369dffa05f386e554f3c0bb))
* update documentation for heaters and boilers ([#52](https://github.com/equinor/ecalc/issues/52)) ([2bef707](https://github.com/equinor/ecalc/commit/2bef70731be94ace7d0a2269f2ebf07bd01e82b2))
* update migration guide with ltp- and stp changes ([#42](https://github.com/equinor/ecalc/issues/42)) ([4b0b230](https://github.com/equinor/ecalc/commit/4b0b23011a9d2161741dd52031070307fc6c1b68))


### Miscellaneous Chores {/* #miscellaneous-chores-91 */}

* add 8.3 changelog ([9f4a4af](https://github.com/equinor/ecalc/commit/9f4a4af545126922a38807c51268bd84dfb868db))
* add fluid mixing checks ([53c1626](https://github.com/equinor/ecalc/commit/53c1626ebf10edc71c0ba4ef5fcdbe1cd6a32ac0))
* add fluid mixing checks ([0f3ddca](https://github.com/equinor/ecalc/commit/0f3ddcaca1164acad3f5d213b2e8daac05333042))
* add installation filter to flare nmvoc ([#87](https://github.com/equinor/ecalc/issues/87)) ([f37b76d](https://github.com/equinor/ecalc/commit/f37b76d0b3c2f6941585299998205c3a907b41a8))
* add installation filter to remaining ltp-columns ([#91](https://github.com/equinor/ecalc/issues/91)) ([39df792](https://github.com/equinor/ecalc/commit/39df7923d79a393981285986016311e9f1b0848f))
* add power adjustment constant also for compressor trains with interstage pressure ([#136](https://github.com/equinor/ecalc/issues/136)) ([c8a4861](https://github.com/equinor/ecalc/commit/c8a486114ec713358798a5dba2a5500dfbbef21d))
* add test for adjust energy usage on multiple streams and pressures compressor trains ([c8a4861](https://github.com/equinor/ecalc/commit/c8a486114ec713358798a5dba2a5500dfbbef21d))
* add test of count_parentheses ([0d1ce6f](https://github.com/equinor/ecalc/commit/0d1ce6feff7a6aaeecab57fd9a661122b691d3b5))
* add test of validation of operational conditions when suction pressure exceeds discharge pressure ([d218273](https://github.com/equinor/ecalc/commit/d2182730c2fdcd98e54fef8625cd289dc206b2bf))
* added changelog entry about interstage pressure fix ([#95](https://github.com/equinor/ecalc/issues/95)) ([2a1e8b0](https://github.com/equinor/ecalc/commit/2a1e8b085ed87dcbb8da874b64f737721f0ceaae))
* count parentheses in list of tokens only among the elements that are strings ([#94](https://github.com/equinor/ecalc/issues/94)) ([0d1ce6f](https://github.com/equinor/ecalc/commit/0d1ce6feff7a6aaeecab57fd9a661122b691d3b5))
* energy model type not allowed to change over time ([#131](https://github.com/equinor/ecalc/issues/131)) ([670cff2](https://github.com/equinor/ecalc/commit/670cff2154e2881aea25903557a7f187bdab05ee))
* enforce unique fuel type names, and unique emission names within one fuel type ([#84](https://github.com/equinor/ecalc/issues/84)) ([4ea9c63](https://github.com/equinor/ecalc/commit/4ea9c630510015e2030f0840b933ea399cc0734b))
* fix broken link in documentation of GENERATORSETS keyword ([#103](https://github.com/equinor/ecalc/issues/103)) ([329c8e9](https://github.com/equinor/ecalc/commit/329c8e993c217e7685c082b7671a12c4115bba87))
* fix typing of fluid composition ([c0d98b3](https://github.com/equinor/ecalc/commit/c0d98b3a6f4dfb411edfa9bdd8be3c887b28f6da))
* improve documentation on defining compressor charts using CURVE and CURVES ([#97](https://github.com/equinor/ecalc/issues/97)) ([1bde68a](https://github.com/equinor/ecalc/commit/1bde68a38e75255c8f2d6cd88fb5b6ba1ddb97c9))
* improve error message when bad yaml file name ([#77](https://github.com/equinor/ecalc/issues/77)) ([d2eb733](https://github.com/equinor/ecalc/commit/d2eb733264b2d5b2114a785096c9d6abbffea21b))
* merge queue ([d4489c6](https://github.com/equinor/ecalc/commit/d4489c604b807c07a7e41a038cbdfeca9720ade1))
* numpy ndarray typing ([#46](https://github.com/equinor/ecalc/issues/46)) ([9b7b308](https://github.com/equinor/ecalc/commit/9b7b308ea6ce5c0aee5acdf8226cd94b90b448aa))
* pin numpy to compatible numpy version ([35a3640](https://github.com/equinor/ecalc/commit/35a3640a96c376f4d37e74fd62aec0f0a0bf458b))
* remove limiting dependency typer-cli ([8208444](https://github.com/equinor/ecalc/commit/820844475c29460f29a44bb7917ed5bd37d4ad45))
* simplify dependencies for use with komodo ([39c5c36](https://github.com/equinor/ecalc/commit/39c5c365aea85ba333a5a509fe5cfbee1be5d9d0))
* update dependencies to be aligned with external requirements ([fbfbfeb](https://github.com/equinor/ecalc/commit/fbfbfeb4292011c04d9107218a5b4188e052f7ff))
* update snapshots after power adjustment constant fix for compressor trains with interstage pressure ([c8a4861](https://github.com/equinor/ecalc/commit/c8a486114ec713358798a5dba2a5500dfbbef21d))


### Code Refactoring {/* #code-refactoring-59 */}

* consumer system v2 ([248dabb](https://github.com/equinor/ecalc/commit/248dabb595a12ed6ca9a0f8ef519f5439a3b0964))
* ensure neqsim fluid is contained to FluidStream object ([#118](https://github.com/equinor/ecalc/issues/118)) ([d1d6ad6](https://github.com/equinor/ecalc/commit/d1d6ad6fa1c6cfdf4eee428477995c6f163fa11a))
* enthalpy calculations ([#109](https://github.com/equinor/ecalc/issues/109)) ([a01a215](https://github.com/equinor/ecalc/commit/a01a2153fe904d191150c4ced09257dc45484194))
* enthalpy calculations ([#110](https://github.com/equinor/ecalc/issues/110)) ([cf7d1a9](https://github.com/equinor/ecalc/commit/cf7d1a9e975fece41b98f4ab6c7bbb3edb562735))
* improve naming and documentation ([94be7fa](https://github.com/equinor/ecalc/commit/94be7fa714a0db20944e9b35d1867d11a0748e7f))
* molar_mass_kg_per_mol is not used in the code ([3ea535e](https://github.com/equinor/ecalc/commit/3ea535ef68ead2b600b33319c1ed70907e7ba681))
* move NeqSimfluid creation into NeqSim wrapper ([57c4b24](https://github.com/equinor/ecalc/commit/57c4b244d6449c6b43bcea75a1f7ed1f82ccfc8c))
* NeqSim mapping ([#120](https://github.com/equinor/ecalc/issues/120)) ([0a0b2fe](https://github.com/equinor/ecalc/commit/0a0b2fea564c1695bb920145086f23bccac91528))
* remove FluidStream copy ([#119](https://github.com/equinor/ecalc/issues/119)) ([0e30ab2](https://github.com/equinor/ecalc/commit/0e30ab288b18fecbde62067564ac235d6c58dae1))
* Use a list comprehension to create a transformed list ([#112](https://github.com/equinor/ecalc/issues/112)) ([5d7292b](https://github.com/equinor/ecalc/commit/5d7292bdafd16bc74b2e9b8bc13e97cf279fd9f7))


### Tests {/* #tests-18 */}

* add test for fluid stream mixing ([0ba8f8f](https://github.com/equinor/ecalc/commit/0ba8f8fff9503b791b6edaf16c45cb3d922d6c2b))


### Continuous Integration {/* #continuous-integration-22 */}

* create release-please pr against correct branch ([be9426a](https://github.com/equinor/ecalc/commit/be9426a774b8704b2f22e9a83544e07bd92a8808))
* fix issue with api reference docs generation ([#44](https://github.com/equinor/ecalc/issues/44)) ([42c1402](https://github.com/equinor/ecalc/commit/42c140269a9e8a6d5f09e9354d14ae51d02f3e81))
* fix syntax for gh action workflow ([d8700dd](https://github.com/equinor/ecalc/commit/d8700dd9bccd40cb4b3bdb75119e0bd47baf3985))
* Lock pydantic version in CI and update hooks ([#106](https://github.com/equinor/ecalc/issues/106)) ([2ea517e](https://github.com/equinor/ecalc/commit/2ea517e79a34195e561a4897798bd24ef9cae6ae))
* remove duplicate build of docs ([#62](https://github.com/equinor/ecalc/issues/62)) ([e5b896b](https://github.com/equinor/ecalc/commit/e5b896b9f46a7e13c6d806237c4d4bef44833b77))
* set default ownership for source ([16d54f1](https://github.com/equinor/ecalc/commit/16d54f1a30368d92ead377baceef98820754c25f))
* support hotfix releases ([0346929](https://github.com/equinor/ecalc/commit/03469295d20526e391938a5830d1513088a8803f))
* update pre-commit settings ([6092255](https://github.com/equinor/ecalc/commit/6092255da9ca373537b162b21190bfe9f138a027))

## [8.2.2](https://github.com/equinor/ecalc/compare/v8.2.1...v8.2.2) (2023-05-28) {/* #822-2023-05-28 */}


### Bug Fixes {/* #bug-fixes-70 */}

* allow electrical driven consumers in consumer system v2 ([92cb4fa](https://github.com/equinor/ecalc/commit/92cb4faa7bfa525af6527892eab2dd38606b2033))
* cast float to numpy array in function call ([#39](https://github.com/equinor/ecalc/issues/39)) ([250928c](https://github.com/equinor/ecalc/commit/250928c2b573f6148129ec32bc54932cbb2cb4a0))
* **NeqSim Wrapper:** inconsistent return type ([9482421](https://github.com/equinor/ecalc/commit/94824210b4c2da666d9280ee581e3a98463e4742))
* output emissions in fixed and predicted order ([059dab5](https://github.com/equinor/ecalc/commit/059dab592bf396eb20d4b825b8358fc10793ca5d))


### Continuous Integration {/* #continuous-integration-23 */}

* enable mypy for neqsim wrapper ([871c038](https://github.com/equinor/ecalc/commit/871c038c756ba40fc1c43bfbee7f83b0f4fd5390))
* parallelize tests in docker ([4e73b68](https://github.com/equinor/ecalc/commit/4e73b680147c558e4e7cb0d44a78cfaa0e1a357f))
* remove docker tests ([a2b5c1a](https://github.com/equinor/ecalc/commit/a2b5c1a7158d81094982724a63748ca4798f14ca))
* use xdist to parallelize test suite ([2895ae7](https://github.com/equinor/ecalc/commit/2895ae7361878ea94d0d5be4a04a6ffbe0067b3d))


### Tests {/* #tests-19 */}

* compare consumer system v1 vs v2 both fuel and power consumers ([74fafce](https://github.com/equinor/ecalc/commit/74fafce276b93c9495bcfa1c2800c2a866bfa388))


### Code Refactoring {/* #code-refactoring-60 */}

* even more typing! ([a7b22e2](https://github.com/equinor/ecalc/commit/a7b22e23fa73d4e0cd35750f7ea6cea5e52f8abd))
* fix more typing ([08394a3](https://github.com/equinor/ecalc/commit/08394a3ce3969976674532ccf8c3876265315035))
* make units lowercase in function names ([272f0d7](https://github.com/equinor/ecalc/commit/272f0d7274986bc54c0717e7964d5a48c9a06723))
* raise exceptions from error ([ee6e474](https://github.com/equinor/ecalc/commit/ee6e4742da1c3201abe8969d2dfedb1c2d4b369b))
* remove duplicate function for converting to standard rate ([93de4f4](https://github.com/equinor/ecalc/commit/93de4f4d10b10763428d933e7afc3dea277a31ac))
* remove unused code ([7ccf2c1](https://github.com/equinor/ecalc/commit/7ccf2c1dfd6d51242032d1b7bf45c52f6b7e90f5))
* rename function variables ([c56693a](https://github.com/equinor/ecalc/commit/c56693a9e982c7e2275cc277939624c7812e9b65))
* typing and typos ([936b941](https://github.com/equinor/ecalc/commit/936b9417da0723871d6c46f258d256a8967f934c))


### Documentation {/* #documentation-41 */}

* add docstrings to undocumented functions ([064adfa](https://github.com/equinor/ecalc/commit/064adfa204c2c9f21588c30dc2c2cf3d2375c8a7))
* update compressor pressure control ([#14](https://github.com/equinor/ecalc/issues/14)) ([1da1999](https://github.com/equinor/ecalc/commit/1da1999ac4dfaf21abd50e9d9ecc94102a0427e2))


### Miscellaneous Chores {/* #miscellaneous-chores-92 */}

* add consumer function utils ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* add consumer system v2 sub results ([b78b035](https://github.com/equinor/ecalc/commit/b78b03504c4a46114062aded6661f00400c6ca06))
* add testing of condition in consumer system consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* capture return values from a decorated function ([09ef23e](https://github.com/equinor/ecalc/commit/09ef23e92bf2755c7b83c7de5e9cbe9ee862db05)), closes [#4489](https://github.com/equinor/ecalc/issues/4489)
* capture valid neqsim states ([f9c8b09](https://github.com/equinor/ecalc/commit/f9c8b09f36d1f9a965b94cd32ef2d7b47c910a75))
* change to absolute image links in readme ([#16](https://github.com/equinor/ecalc/issues/16)) ([9a54f51](https://github.com/equinor/ecalc/commit/9a54f516613509bd6d5595f8afc1e5dce7ac860a))
* conditions in tabular consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* correct link to documentation from README.md ([f185a7f](https://github.com/equinor/ecalc/commit/f185a7f8c389d4f9f5e087b68bfc83cc4fddad74))
* coverage from coverage.py is not directly supported ([8e76c8a](https://github.com/equinor/ecalc/commit/8e76c8ab90d455613868e4343d6a2f61ccfb2a68))
* enable B904 ([65ac18b](https://github.com/equinor/ecalc/commit/65ac18ba23178c57886c1a77b74b2ee52c6d7a60))
* evaluate consumer system v2 consumers according to input order ([0088232](https://github.com/equinor/ecalc/commit/00882321d823f74cf37f0b42e9771775b8eb34db))
* fix badges ([dd2fd6b](https://github.com/equinor/ecalc/commit/dd2fd6be194d306ae1ef969b13c43aea7352db58))
* migration guide changed resampling method ([#38](https://github.com/equinor/ecalc/issues/38)) ([d4f11dc](https://github.com/equinor/ecalc/commit/d4f11dc49ce5eef29f6982f9514f6664ef18c764))
* move conditioning for consumer system consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* move conditions for compressor consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* move conditions for direct consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* move conditions in pump consumer function ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* move evaluation of conditions before calculations ([#24](https://github.com/equinor/ecalc/issues/24)) ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* remove energy usage before conditioning from tests ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* remove energy_usage_before_conditioning from results ([50e2d66](https://github.com/equinor/ecalc/commit/50e2d667a37fc5f09a4c76615be0b21a42e2c703))
* set power to zero when rate (and fuel consumption) is zero ([#27](https://github.com/equinor/ecalc/issues/27)) ([1ee5bfd](https://github.com/equinor/ecalc/commit/1ee5bfd2af30482683698172cd2a9c512f793b77))
* typo ([9c3af00](https://github.com/equinor/ecalc/commit/9c3af00b4bcf5e3e57a99c97d3cc9028faeca307))
* typo ([389db6f](https://github.com/equinor/ecalc/commit/389db6f29e7a7ff9044b7bac5fb0e6fddba1687d))
* update dependencies to latest compatible ([5809862](https://github.com/equinor/ecalc/commit/58098624c64693d20591bc96d79c2cbc61e3b5a6))
* update description etc in readme ([f37dbb7](https://github.com/equinor/ecalc/commit/f37dbb7b97ade6c358b89e288ba644b06d546187))
* update docstring for numeric_methods ([be435c3](https://github.com/equinor/ecalc/commit/be435c3c96bc378614c4f761410c005be77025a4))
* update test snapshots ([1ee5bfd](https://github.com/equinor/ecalc/commit/1ee5bfd2af30482683698172cd2a9c512f793b77))

## 8.2.1 (2023-05-09) {/* #821-2023-05-09 */}


### Miscellaneous Chores {/* #miscellaneous-chores-93 */}

* initial commit ([e4a59f0](https://github.com/equinor/ecalc/commit/e4a59f03f716c7ceb1d3df50af6ef3cc76c405cd))
* release 8.2.1 ([9d66de6](https://github.com/equinor/ecalc/commit/9d66de6199b35d3bfd279fd1fe96806b05e6d594))
* update documentation url ([6443ecf](https://github.com/equinor/ecalc/commit/6443ecf7324e6ee33d02bfa1a3f7b9168f19a612))


### Continuous Integration {/* #continuous-integration-24 */}

* enable publish to pypi ([#15](https://github.com/equinor/ecalc/issues/15)) ([fe6f069](https://github.com/equinor/ecalc/commit/fe6f069b12119b62d054a635eb038b37a4394415))
