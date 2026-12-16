import type { Config } from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

import { themes as prismThemes } from 'prism-react-renderer';
import prismDark from './src/utils/prismDark';
import math from 'remark-math';
import katex from 'rehype-katex';
import localSearch from '@easyops-cn/docusaurus-search-local';
import { resolve } from 'path';

// The docs are published as one build per version on GitHub Pages:
//   /ecalc/          redirect to the latest release (docs/static-root, published from main)
//   /ecalc/vX.Y/     one folder per minor release (the newest are kept)
//   /ecalc/next/     unreleased docs built from main
// DOCS_BASE_URL selects where this build is served, DOCS_VERSION is the label of this build.
// See .github/workflows/publish-docs.yml and scripts/deploy-versioned-docs.mjs.
const siteRoot = '/ecalc/';
const baseUrl = process.env.DOCS_BASE_URL ?? siteRoot;
const docsVersion = process.env.DOCS_VERSION ?? 'local';

const config: Config = {
  future: {
    v4: true,
    faster: true,
  },

  title: 'eCalc™ Docs',
  tagline: 'Documentation for eCalc™',
  url: 'https://equinor.github.io',
  baseUrl: baseUrl,
  customFields: {
    docsVersion,
    docsSiteRoot: siteRoot,
  },
  onBrokenLinks: 'throw',
  onBrokenAnchors: 'throw',
  onDuplicateRoutes: 'throw',
  favicon: 'img/favicon.svg',

  // GitHub pages deployment config.
  organizationName: 'equinor',
  projectName: 'ecalc',
  deploymentBranch: 'gh-pages',

  markdown: {
    mermaid: true,
    hooks: {
      onBrokenMarkdownLinks: 'throw',
    }
  },

  // Even if you don't use internalization, you can use this field to set useful
  // metadata like html lang. For example, if your site is Chinese, you may want
  // to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      ({
        docs: {
          sidebarPath: './sidebars.ts',
          editUrl:
            'https://github.com/equinor/ecalc/tree/main/docs/',
          remarkPlugins: [math],
          rehypePlugins: [katex],
        },
        blog: false,
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],
  themeConfig: {
      mermaid: {
        options: {
          themeVariables: { fontSize: '11px' },
          flowchart: { padding: 12, htmlLabels: true, wrappingWidth: 160 },
        },
      },
      navbar: {
        title: '',
        logo: {
          alt: 'eCalc Logo',
          src: 'img/logo.svg',
          href: '/',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'about',
            position: 'left',
            label: 'Docs',
          },
          {
            type: 'docSidebar',
            sidebarId: 'contribute',
            position: 'left',
            label: 'Contribute',
          },
          {
            type: 'docSidebar',
            sidebarId: 'changelog',
            position: 'left',
            label: 'Changelog',
          },
          {
            type: 'custom-versionDropdown',
            position: 'right',
          },
          {
            href: 'https://github.com/equinor/ecalc',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'More',
            items: [
              {
                label: 'GitHub',
                href: 'https://github.com/equinor/ecalc',
              },
            ],
          },
        ],
        copyright: `eCalc™ Copyright © ${new Date().getFullYear()} Equinor ASA. Built with Docusaurus.`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismDark,
        magicComments: [
          // Remember to extend the default highlight class name as well!
          {
            className: 'theme-code-block-highlighted-line',
            line: 'highlight-next-line',
            block: {start: 'highlight-start', end: 'highlight-end'},
          },
          {
            className: 'code-block-old-line',
            line: 'This is old',
            block: {start: 'highlight-old-start', end: 'highlight-old-end'},
          },
          {
            className: 'code-block-new-line',
            line: 'This is new',
            block: {start: 'highlight-new-start', end: 'highlight-new-end'},
          },
        ],
      },
    } satisfies Preset.ThemeConfig,
  stylesheets: [
    {
      href: 'https://cdn.jsdelivr.net/npm/katex@0.16.10/dist/katex.min.css',
      type: 'text/css',
      integrity:
        'sha384-wcIxkf4k558AjM3Yz3BBFQUbk/zgIYC2R0QpeeYb+TwlBVMrlgLqwRjRtGZiK7ww',
      crossorigin: 'anonymous',
    },
  ],
  themes: [
    // ... Your other themes.
    '@docusaurus/theme-mermaid',
    [
      localSearch,
      ({
        // `hashed` is recommended as long-term-cache of index file is possible.
        hashed: true,
        explicitSearchResultPath: true,
      }),
    ],
  ],
  plugins: [
    [
        'docusaurus-plugin-module-alias',
        {
            alias: {
                '@examples': resolve(__dirname, '../src/libecalc/examples/'),
            },
        },
    ],
],
};

export default config;
