import { source } from '@/lib/source';
import { DocsBody } from 'fumadocs-ui/page';
import components from 'fumadocs-ui/mdx';
import ChartRegistry from '@/components/charts/chart-registry';
import { UniversalChart } from '@/components/charts/universal-chart';

export default function EconomicsPage() {
    const page = source.getPage(['market-insights', 'economics']);
    if (!page) throw new Error('Missing canonical economics page');
    const Body = page.data.body;
    return <DocsBody><Body components={{ ...components, ChartRegistry, UniversalChart }} /></DocsBody>;
}
