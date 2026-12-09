# Model invocation price

> Model invocation uses the pay-as-you-go billing method by default, covering the billing rules and prices of various models.

<meta property="og:title" content="Model invocation price" />

<Note>
  This article only shows the <strong>original</strong> model invocation prices. Go to the [Model Studio console](https://modelstudio.console.alibabacloud.com/ap-southeast-1/model/market) to view promotional offers. Actual discounts are subject to your bills.
</Note>

<Note>
  Some models support <strong>context cache</strong> (explicit cache and implicit cache). Input tokens that hit the cache and tokens used to create an explicit cache are billed at unit prices different from standard input (for example, explicit cache creation is billed at 125% of the standard input unit price, and cache hits are billed at 10%). The input unit prices in the price tables of this article do <strong>not</strong> include cache prices. For the billing rules, unit price discounts, and supported models of caching, see [Context cache](/help/en/model-studio/context-cache).
</Note>

## Tiered billing rules <span id="d3be061317ozi" />

Some Model Studio models use tiered billing. The unit price depends on the total number of input tokens in a single request. All tokens in that request are billed at the unit price of the corresponding tier.

In billing ranges, K indicates 1,000 and M indicates 1,000,000. For example, 128K means 128,000 tokens, 256K means 256,000 tokens, and 1M means 1,000,000 tokens.

For example, a model has two billing ranges: 0 \< Token ≤ 32K and 32K \< Token ≤ 128K. If you input 100K tokens, since the value falls in the second range (32K \< 100K ≤ 128K), all tokens are billed at the unit price of the second tier.

## Text Generation - Qwen <span id="52500fd0880my" />

### Qwen Max <span id="f82b6d3f48h8m" />

Billing rule: Billed by input tokens and output tokens.

Factors that affect billing: If the model supports [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai), the unit prices of its input and output tokens are both billed at 50% of the real-time inference price; if the model supports [context cache](/help/en/model-studio/context-cache), only input tokens enjoy discounts. The two cannot take effect at the same time.

<Note>
  The free quotas listed in the following table apply only to the Singapore region.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>

          <td style={{ verticalAlign: "top" }}>
            -
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-06-08

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-preview

            > The current capabilities are equivalent to qwen3.7-max-2026-05-17
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Thinking mode only
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-17
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Thinking mode only
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>

    ##### More Models <span id="cbd82810644gh" />

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-max

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking mode only
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-06-08

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>
      </tbody>
    </table>

    ##### More Models <span id="3ac7ff9a27nxw" />

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Number of input tokens per request</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-max</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>Non-thinking mode only</p></td><td style={{ verticalAlign: "top" }}><p>No tiered pricing</p></td><td style={{ verticalAlign: "top" }}><p>\$0.345</p></td><td style={{ verticalAlign: "top" }}><p>\$1.377</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <Note>
      The following table shows the <strong>Original</strong> prices. Some models offer limited-time time-based discounts (see the label next to the price). Off-peak hours are from 22:00 to 8:00 the next day in UTC+8, and all other hours are Peak, subject to the billing time.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-06-08

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <Note>
      The following table shows the <strong>Original</strong> prices. Some models offer limited-time time-based discounts (see the label next to the price). Off-peak hours are from 22:00 to 8:00 the next day in UTC+8, and all other hours are Peak, subject to the billing time.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-06-08

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <Note>
      The following table shows the <strong>Original</strong> prices. Some models offer limited-time time-based discounts (see the label next to the price). Off-peak hours are from 22:00 to 8:00 the next day in UTC+8, and all other hours are Peak, subject to the billing time.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Virginia
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.5
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-06-08

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <Note>
      The following table shows the <strong>Original</strong> prices. Some models offer limited-time time-based discounts (see the label next to the price). Off-peak hours are from 22:00 to 8:00 the next day in UTC+8, and all other hours are Peak, subject to the billing time.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.3%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.413
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.24
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-max-0902

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max

            > The current capabilities are equivalent to qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.7-max-2026-05-20

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen Plus <span id="3ca9f7fa60u88" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <Note>
      The limited-time discounts shown in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.26%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.4<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.2<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            -
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.5-plus

            > Current capabilities are equivalent to qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-04-20
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus-latest
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-2025-07-14
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-2025-04-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-2025-01-25
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            -
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <Note>
      The limited-time discounts shown in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.276<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.826<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus-2026-04-02
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus

            > Current capabilities are equivalent to qwen3.5-plus-2026-02-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-04-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-02-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus-latest
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-2025-07-14
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-2025-04-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>
      </tbody>
    </table>

    ##### More Models <span id="b0c1760b46fvx" />

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-plus-2025-01-25</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>No tiered pricing</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-plus-2025-01-12</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>No tiered pricing</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-plus-2024-12-20</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>No tiered pricing</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <Note>
      - The following table shows <strong>original prices</strong>. Some models offer limited-time off-peak discounts (see the labels next to the prices). Off-peak hours are from 22:00 to 8:00 the next day (UTC+8), and all other hours are Peak hours, based on the billing time.
      - The limited-time discounts marked in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.276<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.826<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <Note>
      - The following table shows <strong>original prices</strong>. Some models offer limited-time off-peak discounts (see the labels next to the prices). Off-peak hours are from 22:00 to 8:00 the next day (UTC+8), and all other hours are Peak hours, based on the billing time.
      - The limited-time discounts marked in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.276<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.826<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus

            > Current capabilities are equivalent to qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <Note>
      - The following table shows <strong>original prices</strong>. Some models offer limited-time off-peak discounts (see the labels next to the prices). Off-peak hours are from 22:00 to 8:00 the next day (UTC+8), and all other hours are Peak hours, based on the billing time.
      - The limited-time discounts marked in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.276<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.826<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.4<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.2<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus

            > Current capabilities are equivalent to qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-plus-2026-02-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.688
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.44
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus

            > Current capabilities are equivalent to qwen-plus-2025-12-01
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.345
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.868
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.441
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.689
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.881
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.175
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-plus-2025-12-01
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <Note>
      The limited-time discounts shown in the table are for reference only; actual discounts are subject to your bills.
    </Note>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.75%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Non-thinking mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Thinking mode (chain-of-thought + response)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Japan
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.4<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.6<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.2<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$4.8<strong>(limited-time 20% discount)</strong>
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Japan
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus

            > The current capabilities are equivalent to qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.276<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$1.101<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$0.826<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Original \$3.301<strong>(limited-time off-peak 60% discount)</strong> Peak 20% discount
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.7-plus-2026-05-26

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.276
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.101
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.826
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus

            > Current capabilities are equivalent to qwen3.6-plus-2026-04-02

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-plus-2026-04-02
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.651
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6.602
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen Flash <span id="abf36317c47td" />

Billing rule: Billed by input tokens and output tokens.

Factors that affect billing: If the model supports [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai), the unit prices of its input and output tokens are both billed at 50% of the real-time inference price; if the model supports [context cache](/help/en/model-studio/context-cache), only input tokens enjoy discounts. The two cannot take effect at the same time.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.26%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.47
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>

          <td style={{ verticalAlign: "top" }}>
            -
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.030
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.130
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.400
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.200
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.800
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.030
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.130
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.400
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.200
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.800
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-flash

            > Current capabilities are equivalent to qwen-flash-2025-07-28

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.05
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-flash-2025-07-28
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.05
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25.04%" }} />

        <col style={{ width: "25.04%" }} />

        <col style={{ width: "25.04%" }} />

        <col style={{ width: "24.88%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash-2026-04-16
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash

            > Current capabilities are equivalent to qwen-flash-2025-07-28

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash-2025-07-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.47
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "19.88%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.47
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash

            > Current capabilities are equivalent to qwen-flash-2025-07-28

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash-2025-07-28
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "20.03%" }} />

        <col style={{ width: "19.88%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.47
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.030
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.130
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.400
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.200
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.800
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash

            > Current capabilities are equivalent to qwen3.5-flash-2026-02-23
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.5-flash-2026-02-23
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.029
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.147
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.172
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.72
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash

            > Current capabilities are equivalent to qwen-flash-2025-07-28

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-flash
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.05
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen-flash-2025-07-28
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.022
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.087
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.173
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.721
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen-flash-2025-07-28
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.05
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "19.98%" }} />

        <col style={{ width: "19.98%" }} />

        <col style={{ width: "19.98%" }} />

        <col style={{ width: "19.98%" }} />

        <col style={{ width: "20.08%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input token range per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.113
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.382
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash

            > Current capabilities are equivalent to qwen3.7-flash-2026-07-15

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3.7-flash-2026-07-15
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.028
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.110
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.083
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.330
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.660
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash

            > Current capabilities are equivalent to qwen3.6-flash-2026-04-16

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            qwen3.6-flash-2026-04-16
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.165
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.99
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.961
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen Omni <span id="ea2cc071fdn3e" />

Billing rules: You are billed by input tokens and output tokens. For the token calculation rules for different modalities, see [Billing and rate limits](/help/en/model-studio/qwen-omni#12db7427b94qt).

<Note>
  The Qwen3.8-Omni, Qwen3.5-Omni, and Qwen3-Omni series only offer a free quota in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** | **Free quota**[(note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)<br /><sup>Validity: Within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup> |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `qwen3.8-omni-flash` | International                | \$0.15                                    | \$0.016                                             | \$0.47                                     | 1 million tokens                                                                                                                                                                                                                    |
| `qwen3.8-omni-flash` | Global                       | \$0.113                                   | \$0.014                                             | \$0.382                                    | -                                                                                                                                                                                                                                   |

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Text/Image/Video</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text</strong>

            > Multimodal input
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text + Audio</strong>

            > Only audio is billed
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus

            > Current capabilities are equivalent to qwen3.5-omni-plus-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$44
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$44
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash

            > Current capabilities are equivalent to qwen3.5-omni-flash-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11.9
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11.9
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>

    <Accordion title="More Models">
      <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
        <colgroup>
          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />

          <col style={{ width: "10%" }} />
        </colgroup>

        <thead>
          <tr>
            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Model ID</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Service Deployment Scope</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Mode</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Input unit price (per million tokens)</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Output unit price (per million tokens)</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

              <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
            </th>
          </tr>

          <tr>
            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Audio</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Image/Video</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Only plain text input is supported
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Multimodal input
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text + Audio</strong>

              > Only audio is billed
            </th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td style={{ verticalAlign: "top" }}>
              qwen3-omni-flash
            </td>

            <td style={{ verticalAlign: "top" }}>
              International
            </td>

            <td style={{ verticalAlign: "top" }}>
              Non-thinking and thinking modes
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.43
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$3.81
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.78
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$1.66
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$3.06
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$15.11
            </td>

            <td style={{ verticalAlign: "top" }}>
              <p>None</p>
            </td>
          </tr>
        </tbody>
      </table>
    </Accordion>
  </Tab>

  <Tab title="China (Beijing)">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ |
| `qwen3.8-omni-flash` | the Chinese mainland         | \$0.113                                   | \$0.014                                             | \$0.382                                    |

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Text/Image/Video</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text</strong>

            > Multimodal input
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text + Audio</strong>

            > Only audio is billed
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus

            > Current capabilities are equivalent to qwen3.5-omni-plus-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.96
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.29
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$5.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$29.29
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.96
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.29
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$5.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$29.29
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash

            > Current capabilities are equivalent to qwen3.5-omni-flash-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.48
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.83
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.9
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.48
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.83
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.9
          </td>
        </tr>
      </tbody>
    </table>

    <Accordion title="More Models">
      <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
        <colgroup>
          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />
        </colgroup>

        <thead>
          <tr>
            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Model ID</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Service Deployment Scope</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Mode</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Input unit price (per million tokens)</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Output unit price (per million tokens)</strong>
            </th>
          </tr>

          <tr>
            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Audio</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Image/Video</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Only plain text input is supported
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Multimodal input
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text + Audio</strong>

              > Only audio is billed
            </th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td style={{ verticalAlign: "top" }}>
              qwen3-omni-flash
            </td>

            <td style={{ verticalAlign: "top" }}>
              the Chinese mainland
            </td>

            <td style={{ verticalAlign: "top" }}>
              Non-thinking and thinking modes
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.258
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$2.265
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.473
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.989
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$1.821
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$8.974
            </td>
          </tr>
        </tbody>
      </table>
    </Accordion>
  </Tab>

  <Tab title="Hong Kong (China)">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ |
| `qwen3.8-omni-flash` | Global                       | \$0.113                                   | \$0.014                                             | \$0.382                                    |
  </Tab>

  <Tab title="Japan (Tokyo)">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ |
| `qwen3.8-omni-flash` | Global                       | \$0.113                                   | \$0.014                                             | \$0.382                                    |
  </Tab>

  <Tab title="Germany (Frankfurt)">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ |
| `qwen3.8-omni-flash` | Global                       | \$0.113                                   | \$0.014                                             | \$0.382                                    |
  </Tab>

  <Tab title="United States (Virginia)">
| **Model ID**         | **Service Deployment Scope** | **Input unit price (per million tokens)** | **Cache hit input unit price (per million tokens)** | **Output unit price (per million tokens)** |
| -------------------- | ---------------------------- | ----------------------------------------- | --------------------------------------------------- | ------------------------------------------ |
| `qwen3.8-omni-flash` | Global                       | \$0.113                                   | \$0.014                                             | \$0.382                                    |
  </Tab>
</Tabs>

### Qwen Omni-Realtime <span id="35a60b712d2if" />

Billing rule: You are billed based on input tokens and output tokens. For the token calculation rules of different modalities, see [Billing and rate limits](/help/en/model-studio/realtime#dc0370c95d3ja).

When generating speech output, the audio and the corresponding text of `qwen3.8-omni-flash-realtime` are billed at the audio output and text output unit prices respectively; the Qwen3.5-Omni-Realtime series only bills for audio, and the corresponding text is not billed.

<Note>
  The free quota indicated in the table applies only to the Singapore region; all other regions have no free quota.
</Note>

<Tabs>
  <Tab title="Singapore">
    Unit price: USD/million tokens.

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "13%" }} /><col style={{ width: "13%" }} /><col style={{ width: "13%" }} /><col style={{ width: "13%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Text/Image/Video</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p><code>qwen3.8-omni-flash-realtime</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.23</p></td><td style={{ verticalAlign: "top" }}><p>\$0.93</p></td><td style={{ verticalAlign: "top" }}><p>\$0.70</p></td><td style={{ verticalAlign: "top" }}><p>\$1.87</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Text/Image</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text</strong>

            > Multimodal input
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text + Audio</strong>

            > Only audio is billed
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-realtime

            > Current capabilities are equivalent to qwen3.5-omni-plus-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$16.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$62
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$16.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$12.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$62
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-realtime

            > Current capabilities are equivalent to qwen3.5-omni-flash-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.55
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$17.7
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.55
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$17.7
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>

    <Accordion title="More Models">
      <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
        <colgroup>
          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />

          <col style={{ width: "11.111111%" }} />
        </colgroup>

        <thead>
          <tr>
            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Model ID</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Service Deployment Scope</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Input unit price (per million tokens)</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Output unit price (per million tokens)</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

              <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
            </th>
          </tr>

          <tr>
            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Audio</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Image</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Only plain text input is supported
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Multimodal input
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text + Audio</strong>

              > Only audio is billed
            </th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td style={{ verticalAlign: "top" }}>
              qwen3-omni-flash-realtime-2025-09-15
            </td>

            <td style={{ verticalAlign: "top" }}>
              International
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.52
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$4.57
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.94
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$1.99
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$3.67
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$18.13
            </td>

            <td style={{ verticalAlign: "top" }}>
              <p>None</p>
            </td>
          </tr>
        </tbody>
      </table>
    </Accordion>
  </Tab>

  <Tab title="China (Beijing)">
    Unit price: USD/million tokens.

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "32%" }} /><col style={{ width: "17%" }} /><col style={{ width: "17%" }} /><col style={{ width: "17%" }} /><col style={{ width: "17%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Text/Image/Video</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Audio</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p><code>qwen3.8-omni-flash-realtime</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.212</p></td><td style={{ verticalAlign: "top" }}><p>\$0.848</p></td><td style={{ verticalAlign: "top" }}><p>\$0.636</p></td><td style={{ verticalAlign: "top" }}><p>\$1.696</p></td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Text/Image</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text</strong>

            > Multimodal input
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Text + Audio</strong>

            > Only audio is billed
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-realtime

            > Current capabilities are equivalent to qwen3.5-omni-plus-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.38
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$41.26
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-plus-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.38
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$11
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.25
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$41.26
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-realtime

            > Current capabilities are equivalent to qwen3.5-omni-flash-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.45
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.71
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.75
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$14.71
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-omni-flash-realtime-2026-03-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.45
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.71
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.75
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$14.71
          </td>
        </tr>
      </tbody>
    </table>

    <Accordion title="More Models">
      <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
        <colgroup>
          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />

          <col style={{ width: "12.5%" }} />
        </colgroup>

        <thead>
          <tr>
            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Model ID</strong>
            </th>

            <th rowSpan={2} style={{ verticalAlign: "top" }}>
              <strong>Service Deployment Scope</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Input unit price (per million tokens)</strong>
            </th>

            <th colSpan={3} style={{ verticalAlign: "top" }}>
              <strong>Output unit price (per million tokens)</strong>
            </th>
          </tr>

          <tr>
            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Audio</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Image</strong>
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Only plain text input is supported
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text</strong>

              > Multimodal input
            </th>

            <th style={{ verticalAlign: "top" }}>
              <strong>Text + Audio</strong>

              > Only audio is billed
            </th>
          </tr>
        </thead>

        <tbody>
          <tr>
            <td style={{ verticalAlign: "top" }}>
              qwen3-omni-flash-realtime-2025-09-15
            </td>

            <td style={{ verticalAlign: "top" }}>
              the Chinese mainland
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.315
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$2.709
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$0.559
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$1.19
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$2.179
            </td>

            <td style={{ verticalAlign: "top" }}>
              \$10.766
            </td>
          </tr>
        </tbody>
      </table>
    </Accordion>
  </Tab>
</Tabs>

### Qwen VL <span id="ec782f3160h18" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.29%" }} />

        <col style={{ width: "14.26%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.143
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.215
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.15
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.43
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.301
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.143
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.215
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.15
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.43
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.301
          </td>
        </tr>

        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            European Union
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.67%" }} />

        <col style={{ width: "16.65%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            qwen3-vl-plus

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td rowSpan={3} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.143
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.215
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.15
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.43
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.301
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen OCR <span id="e6080f78724xc" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr

            > Current capabilities are equivalent to qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.07
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.16
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.07
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.16
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333333%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-ocr
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.069
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.275
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr

            > Current capabilities are equivalent to qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr-2024-10-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr

            > Current capabilities are equivalent to qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr

            > Current capabilities are equivalent to qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-vl-ocr-2025-11-20
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.043
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.072
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen math models <span id="2487704951q3p" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj"><strong>(Note)</strong></a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-math-plus-2024-09-19</p></td><td style={{ verticalAlign: "top" }}><p>\$0.574</p></td><td style={{ verticalAlign: "top" }}><p>\$1.721</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### QwenCoder <span id="0365e58a40d6a" />

Billing rule: Billed by input tokens and output tokens.

Factors that affect billing: If the model supports [context cache](/help/en/model-studio/context-cache), only input tokens are eligible for discounts.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash

            > The current capabilities are equivalent to those of qwen3-coder-flash-2025-07-28
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.8
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.6
          </td>
        </tr>

        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash-2025-07-28
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.5
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.5
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.8
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.6
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    ##### qwen3-coder series models <span id="e0f864ed0chq2" />

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash

            > The current capabilities are equivalent to those of qwen3-coder-flash-2025-07-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>

        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash-2025-07-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash

            > The current capabilities are equivalent to those of qwen3-coder-flash-2025-07-28

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>

        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash-2025-07-28
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash

            > The current capabilities are equivalent to those of qwen3-coder-flash-2025-07-28

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>

        <tr>
          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            qwen3-coder-flash-2025-07-28
          </td>

          <td rowSpan={4} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.144
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.574
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤128K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.216
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.861
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            128K\<Token≤256K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.359
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.434
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            256K\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.717
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.584
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen translation models <span id="8f10a1c1680qq" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$2.46</p></td><td style={{ verticalAlign: "top" }}><p>\$7.37</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-flash</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.16</p></td><td style={{ verticalAlign: "top" }}><p>\$0.49</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-lite</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.12</p></td><td style={{ verticalAlign: "top" }}><p>\$0.36</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-plus</p></td><td style={{ verticalAlign: "top" }}><p>\$0.259</p></td><td style={{ verticalAlign: "top" }}><p>\$0.775</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-flash</p></td><td style={{ verticalAlign: "top" }}><p>\$0.101</p></td><td style={{ verticalAlign: "top" }}><p>\$0.280</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-lite</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-plus</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.259</p></td><td style={{ verticalAlign: "top" }}><p>\$0.775</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-flash</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.101</p></td><td style={{ verticalAlign: "top" }}><p>\$0.280</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-lite</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-flash</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.101</p></td><td style={{ verticalAlign: "top" }}><p>\$0.280</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-lite</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-lite</p></td><td style={{ verticalAlign: "top" }}><p>United States</p></td><td style={{ verticalAlign: "top" }}><p>\$0.12</p></td><td style={{ verticalAlign: "top" }}><p>\$0.36</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-plus</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.259</p></td><td style={{ verticalAlign: "top" }}><p>\$0.775</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen data mining models <span id="1333e5f538mlv" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-doc-turbo</p></td><td style={{ verticalAlign: "top" }}><p>\$0.087</p></td><td style={{ verticalAlign: "top" }}><p>\$0.144</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen deep research models <span id="3375aa9de9a73" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-deep-research</p></td><td style={{ verticalAlign: "top" }}><p>\$7.742</p></td><td style={{ verticalAlign: "top" }}><p>\$23.367</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Text Generation-Qwen-Open Source Edition <span id="bf0cd1659fhye" />

### Qwen4 <span id="qwen4-open-source" />

Billing rule: Billed by input tokens and output tokens.

Factors that affect billing: If the model supports [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai), the unit prices of its input and output tokens are both billed at 50% of the real-time inference price; if the model supports [context cache](/help/en/model-studio/context-cache), only input tokens enjoy discounts. The two cannot take effect at the same time.

<Note>
  The free quotas listed in the following table apply only to the Singapore region.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.06
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.36
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Batch calls](/help/en/model-studio/batch-interfaces-compatible-with-openai) at half price

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.057
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.339
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.057
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.339
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.057
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.339
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.057
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.339
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.74%" }} />

        <col style={{ width: "16.3%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen4-35b-a3b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.057
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.339
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen3.8 <span id="ae19c449713w6" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-2.4t-a95b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$6
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-27b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought + response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-2.4t-a95b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.650
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.951
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-27b

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤1M
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.424
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.696
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen3.6 <span id="q36b0h3intl" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.26%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.375</p></td><td style={{ verticalAlign: "top" }}><p>\$2.25</p></td><td style={{ verticalAlign: "top" }}><p>\$2.25</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-27b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.6</p></td><td style={{ verticalAlign: "top" }}><p>\$3.6</p></td><td style={{ verticalAlign: "top" }}><p>\$3.6</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.248</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-27b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.412564</p></td><td style={{ verticalAlign: "top" }}><p>\$2.475384</p></td><td style={{ verticalAlign: "top" }}><p>\$2.475384</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.248</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.6-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.248</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td><td style={{ verticalAlign: "top" }}><p>\$1.485</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen3.5 <span id="1d60b12f980hg" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.29%" }} /><col style={{ width: "14.26%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.5-397b-a17b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.6</p></td><td style={{ verticalAlign: "top" }}><p>\$3.6</p></td><td style={{ verticalAlign: "top" }}><p>\$3.6</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.5-122b-a10b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.4</p></td><td style={{ verticalAlign: "top" }}><p>\$3.2</p></td><td style={{ verticalAlign: "top" }}><p>\$3.2</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.5-27b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.3</p></td><td style={{ verticalAlign: "top" }}><p>\$2.4</p></td><td style={{ verticalAlign: "top" }}><p>\$2.4</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.5-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.25</p></td><td style={{ verticalAlign: "top" }}><p>\$2</p></td><td style={{ verticalAlign: "top" }}><p>\$2</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-397b-a17b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.172</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.43</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-122b-a10b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-27b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.258</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-35b-a3b</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.057</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-397b-a17b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.172</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.43</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-122b-a10b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-27b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.258</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-35b-a3b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.057</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input token range per request</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Non-thinking mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Thinking mode (chain-of-thought + response)</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-397b-a17b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.172</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td><td style={{ verticalAlign: "top" }}><p>\$1.032</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.43</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td><td style={{ verticalAlign: "top" }}><p>\$2.58</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-122b-a10b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.115</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td><td style={{ verticalAlign: "top" }}><p>\$0.917</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.287</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-27b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.258</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td><td style={{ verticalAlign: "top" }}><p>\$2.064</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen3.5-35b-a3b</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>0\<Token≤128K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.057</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td><td style={{ verticalAlign: "top" }}><p>\$0.459</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>128K\<Token≤256K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.229</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td><td style={{ verticalAlign: "top" }}><p>\$1.835</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-VL <span id="6da0c263acfeg" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen2-vl-72b-instruct</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>\$2.294</p></td><td style={{ verticalAlign: "top" }}><p>\$6.881</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen2-vl-7b-instruct</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td colSpan={3} style={{ verticalAlign: "top" }}><p>Limited Time Free</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen2-vl-2b-instruct</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td colSpan={3} style={{ verticalAlign: "top" }}><p>Limited Time Free</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Text Generation-Third-Party Models <span id="9d81c3caebvd7" />

### DeepSeek <span id="c0a8e2d7ces76" />

Billing rule: Billed by input tokens and output tokens.

Some models are billed by peak and off-peak pricing (see the peak and off-peak unit prices marked in the table below): Peak hours are 08:00 to 22:00 UTC+8, and off-peak hours are from 22:00 UTC+8 to 08:00 the next day.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Note>
  DeepSeek-V4-Flash-0731 has been switched to peak and off-peak pricing since 00:00 on 2026-08-17. The unit prices after the adjustment are shown in the table below. For more information, see [DeepSeek-V4-Flash-0731 model price increase notice](https://www.alibabacloud.com/en/notice/detail?_p_lc=1\&id=2097).
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.3

            Off-peak \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.2

            Off-peak \$0.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.3

            Off-peak \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.2

            Off-peak \$0.6
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.800
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.32

            Off-peak \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.96

            Off-peak \$1.98
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.44

            Off-peak \$0.22
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.32

            Off-peak \$0.66
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>

          <td style={{ verticalAlign: "top" }}>
            No free quota
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>

          <td style={{ verticalAlign: "top" }}>
            No free quota
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>

          <td style={{ verticalAlign: "top" }}>
            No free quota
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>

          <td style={{ verticalAlign: "top" }}>
            No free quota
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            No free quota
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-r1-distill-qwen-1.5b
          </td>

          <td colSpan={3} style={{ verticalAlign: "top" }}>
            Limited Time Free
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-r1-distill-llama-70b
          </td>

          <td colSpan={3} style={{ verticalAlign: "top" }}>
            Limited Time Free
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.800
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.32

            Off-peak \$0.66
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25.07%" }} />

        <col style={{ width: "25.07%" }} />

        <col style={{ width: "25.07%" }} />

        <col style={{ width: "24.79%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.65
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Japan
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.8
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Japan
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.44

            Off-peak \$0.22
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.32

            Off-peak \$0.66
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash-1017

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4.1-flash

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.283

            Off-peak \$0.141
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.131

            Off-peak \$0.565
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-flash-0731

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$0.424

            Off-peak \$0.212
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            deepseek-v4-pro-0813

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td style={{ verticalAlign: "top" }}>
            Hong Kong (China)
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$1.272

            Off-peak \$0.636
          </td>

          <td style={{ verticalAlign: "top" }}>
            Peak \$3.816

            Off-peak \$1.908
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Kimi <span id="44eb021def6t5" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="China (Beijing)">
    <table className="table-wide" autofit="false" tablewidth="648" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#977b13081ab56">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>\$2.827</p></td><td style={{ verticalAlign: "top" }}><p>\$14.133</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p></td><td style={{ verticalAlign: "top" }}><p>\$0.894</p></td><td style={{ verticalAlign: "top" }}><p>\$3.713</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.6</p></td><td style={{ verticalAlign: "top" }}><p>\$0.8939</p></td><td style={{ verticalAlign: "top" }}><p>\$3.7131</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.5</p></td><td style={{ verticalAlign: "top" }}><p>\$0.574</p></td><td style={{ verticalAlign: "top" }}><p>\$3.011</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table className="table-wide" autofit="false" tablewidth="956" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$2.827</p></td><td style={{ verticalAlign: "top" }}><p>\$14.133</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.894</p></td><td style={{ verticalAlign: "top" }}><p>\$3.713</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.5</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.574</p></td><td style={{ verticalAlign: "top" }}><p>\$3.011</p></td></tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table className="table-wide" autofit="false" tablewidth="956" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$2.827</p></td><td style={{ verticalAlign: "top" }}><p>\$14.133</p></td></tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2

            Cache hit input: \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$10
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>United States</p></td><td style={{ verticalAlign: "top" }}><p>\$3</p></td><td style={{ verticalAlign: "top" }}><p>\$15</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.894</p></td><td style={{ verticalAlign: "top" }}><p>\$3.713</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.5</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.574</p></td><td style={{ verticalAlign: "top" }}><p>\$3.011</p></td></tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table className="table-wide" autofit="false" tablewidth="956" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$2.827</p></td><td style={{ verticalAlign: "top" }}><p>\$14.133</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.894</p></td><td style={{ verticalAlign: "top" }}><p>\$3.713</p></td></tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table className="table-wide" autofit="false" tablewidth="956" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.837

            Cache hit input: \$0.184
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$9.611
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p><blockquote><a href="/help/en/model-studio/context-cache">Context cache</a> is offered at a discount</blockquote></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$2.827</p></td><td style={{ verticalAlign: "top" }}><p>\$14.133</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p><blockquote><a href="/help/en/model-studio/context-cache">Context cache</a> is offered at a discount</blockquote></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.894</p></td><td style={{ verticalAlign: "top" }}><p>\$3.713</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.5</p><blockquote><a href="/help/en/model-studio/context-cache">Context cache</a> is offered at a discount</blockquote></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.574</p></td><td style={{ verticalAlign: "top" }}><p>\$3.011</p></td></tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Singapore">
    <table className="table-wide" autofit="false" tablewidth="956" style={{ overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "21.861925%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />

        <col style={{ width: "26.046025%" }} />
      </colgroup>

      <thead>
        <tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            kimi-k3.1-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2

            Cache hit input: \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$10
          </td>
        </tr>

        <tr><td style={{ verticalAlign: "top" }}><p>kimi-k3</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$3</p></td><td style={{ verticalAlign: "top" }}><p>\$15</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>kimi-k2.7-code</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.95</p></td><td style={{ verticalAlign: "top" }}><p>\$4</p></td></tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### MiniMax <span id="9ab3aab60e5x7" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            MiniMax-M2.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            Thinking mode only
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.304
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.213
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### GLM <span id="631908b1c86q1" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2-fast-preview
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.800
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.800
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3-prime
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.800
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$8.800
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤200K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.131
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.957
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2-fast-preview
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.200
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.702
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            glm-5.1
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.825
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤200K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            glm-5
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.573
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.580
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤166K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.860
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.154
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.131
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.957
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            glm-5.1
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.825
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤200K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />

        <col style={{ width: "16.666667%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.131
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.957
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            United States
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.4
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.4
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            glm-5.1
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.825
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤200K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.69%" }} />

        <col style={{ width: "16.55%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.131
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.957
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.1
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.65%" }} />

        <col style={{ width: "16.75%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Number of input tokens per request</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            glm-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            No tiered pricing
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.131
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.957
          </td>
        </tr>

        <tr>
          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            glm-5.1

            > [Context cache](/help/en/model-studio/context-cache) enjoys discounts
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td rowSpan={2} style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            0\<Token≤32K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.825
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.301
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            32K\<Token≤200K
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.100
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.851
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### GLM-Zhipu <span id="c711730c5eo49" />

Billing rule: Billed by input tokens and output tokens.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "16.72%" }} />

        <col style={{ width: "16.72%" }} />

        <col style={{ width: "16.72%" }} />

        <col style={{ width: "16.72%" }} />

        <col style={{ width: "16.56%" }} />

        <col style={{ width: "16.56%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Mode</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>

            > <strong>Chain-of-thought and response</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            ZHIPU/GLM-5.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            ZHIPU/GLM-5.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            Non-thinking and thinking modes
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$4.400
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### MindLab <span id="mindlab_intl_pricing_h" />

Billing rule: You are billed for input tokens and output tokens. Input tokens that hit the cache and tokens used to create an explicit cache are billed at separate unit prices. For more information, see the model information page and [Context cache](/help/en/model-studio/context-cache).

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            mindlab/macaron-v1-tall
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.45
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2.60
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            mindlab/macaron-v1.1-venti
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.19
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.74
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            mindlab/macaron-v1.1-coding-venti
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.19
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$3.74
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            mindlab/macaron-v1.1-venti-pro
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$2
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$10
          </td>

          <td style={{ verticalAlign: "top" }}>
            None
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

## Image Generation <span id="bd4fe01684jgj" />

Billing rule: You are billed for the input images and the <strong>number of images</strong> successfully generated. For models that do not specify a price for input images, input is free of charge and only output is billed.

Billing formula: `Fee = Input image unit price × Number of input images + Output image unit price × Number of output images`.

Billing details: Failed requests do not incur any fees and do not consume the free quota.

<Accordion title="Billing example: Some images fail to generate">
  Assume that the input image unit price is 0 and the output image unit price is \$0.10/image. If you call the API to request 4 images but only 3 image URLs are successfully returned, with 1 image failing to generate, you are billed only for the successfully generated images.

  - Billable quantity: 3 images.
  - Fee calculation: 0.1 × 3 = \$0.3.
</Accordion>

### Qwen Image Generation and Editing <span id="9ecc1b872c7g4" />

> You are billed for the number of images input and output. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.003/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/image</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>10 images in total (input and output)</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>-</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.003/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>10 images in total (input and output)</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>-</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "20.04%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "20.04%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "19.99%" }} /><col style={{ width: "20.04%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0-pro</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034380/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>qwen-image-3.0</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>1k</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>\$0.002750/image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2k</p></td><td style={{ verticalAlign: "top" }}><p>\$0.024754/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

#### Qwen image generation and editing 2.0 series <span id="qwen-image-2-0-series-pricing" />

The qwen-image-2.0 series is billed on a per-image basis and supports text-to-image and image-to-image/image editing. Unit prices for each region are as follows.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "13.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/image</p></td><td style={{ verticalAlign: "top" }}><p>10 images</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.016/image</p></td><td style={{ verticalAlign: "top" }}><p>10 images</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-06-22</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-04-22</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-03-03</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-2026-03-03</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "20%" }} /><col style={{ width: "55%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035333/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-06-22</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-04-22</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-pro-2026-03-03</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.0-2026-03-03</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "20%" }} /><col style={{ width: "55%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035333/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "20%" }} /><col style={{ width: "55%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035333/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "20%" }} /><col style={{ width: "55%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035333/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "20%" }} /><col style={{ width: "55%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-pro</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035333/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-image-2.1-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen image translation <span id="fb57a2ecb88hq" />

> Only output is billed. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-image-2.0</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0006/image</p></td><td style={{ verticalAlign: "top" }}><p>100 images</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-image-2.0</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000565/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen-mt-image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000431/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen text-to-image Z-Image <span id="a6061e9fc44vp" />

> Only output is billed. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>z-image-turbo</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>Prompt rewriting disabled (<code>prompt\_extend=false</code>): \$0.015/image</p><p>Prompt rewriting enabled (<code>prompt\_extend=true</code>): \$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>100 images</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>z-image-turbo</p></td><td style={{ verticalAlign: "top" }}><p>Prompt rewriting disabled (<code>prompt\_extend=false</code>): \$0.01434/image</p><p>Prompt rewriting enabled (<code>prompt\_extend=true</code>): \$0.02868/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan text-to-image <span id="74bfcf84a3hq5" />

> Only output is billed. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-t2i</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.5-t2i-preview</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-t2i-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-t2i-flash</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.025/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-t2i-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/image</p></td><td style={{ verticalAlign: "top" }}><p>200 images</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-t2i-turbo</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.025/image</p></td><td style={{ verticalAlign: "top" }}><p>200 images</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-t2i</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.5-t2i-preview</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-t2i-plus</p></td><td style={{ verticalAlign: "top" }}><p>\$0.020070/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-t2i-flash</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-t2i-plus</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-t2i-turbo</p></td><td style={{ verticalAlign: "top" }}><p>\$0.020070/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.0-t2i-turbo</p></td><td style={{ verticalAlign: "top" }}><p>\$0.005735/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-t2i</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-t2i</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx Image Generation and Editing <span id="e1f7b437f6wye" />

> Only output is billed. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.7-image-pro</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/image</p></td><td style={{ verticalAlign: "top" }}><p>50 images</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.7-image</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>50 images</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-image</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.7-image-pro</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068761/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.7-image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.027504/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-image</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.6-image</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx General Image Editing <span id="3e5b884e89kp6" />

> Only output is billed. For billing rules, see [Image Generation](/help/en/model-studio/model-pricing#bd4fe01684jgj).

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.5-i2i-preview</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.5-i2i-preview</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-imageedit</p></td><td style={{ verticalAlign: "top" }}><p>\$0.020070/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Vidu-Image Generation <span id="vidu-img-intl-h3" />

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output image resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>vidu/vidu-image\_reference2image</p></td><td style={{ verticalAlign: "top" }}><p>1K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/image</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>2K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.16/image</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>4K</p></td><td style={{ verticalAlign: "top" }}><p>\$0.24/image</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Video Generation <span id="a3014b42b6u7b" />

### HappyWan-Video Generation <span id="happywan-video-pricing" />

Billing rule: Both input videos and output videos are billed by <strong>video seconds</strong>. Failed requests do not incur fees.

Billing formula: `Fee = Input video duration × input unit price + Output video duration × output unit price`.

- The billable duration of an input video is the <strong>actual number of input video seconds</strong>. If there is no input video, billing is based only on the output video duration.
- The billable duration of an output video is the <strong>number of seconds of successfully generated video</strong>.
- Both the input and output unit prices are determined by the output video resolution, and the fees for the input video and output video are calculated separately.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16%" }} /><col style={{ width: "14%" }} /><col style={{ width: "14%" }} /><col style={{ width: "18%" }} /><col style={{ width: "18%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0408/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.084/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.168/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.28/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.2/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.2/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03816/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.076319/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.152639/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "24%" }} /><col style={{ width: "14%" }} /><col style={{ width: "16%" }} /><col style={{ width: "23%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03816/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.076319/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.152639/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "24%" }} /><col style={{ width: "14%" }} /><col style={{ width: "16%" }} /><col style={{ width: "23%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03816/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.076319/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.152639/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "24%" }} /><col style={{ width: "14%" }} /><col style={{ width: "16%" }} /><col style={{ width: "23%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime-us</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>United States</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0408/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.084/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.168/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.28/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03816/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.076319/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.152639/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "24%" }} /><col style={{ width: "14%" }} /><col style={{ width: "16%" }} /><col style={{ width: "23%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.03816/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.076319/s</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.152639/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happywan</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyHorse-T2V <span id="hh0252" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Unit prices vary by output video resolution (480P/720P/1080P). Failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-t2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.07/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>10 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.14&#47;s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.18/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.24/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-t2v</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.061885/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-t2v</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-t2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-t2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-t2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.165026/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyHorse-I2V-based on first frame <span id="hh0313" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Unit prices vary by output video resolution (480P/720P/1080P). Failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-i2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.07/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>10 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.14&#47;s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.18/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.24/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-i2v</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.061885/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-i2v</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-i2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-i2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-i2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.165026/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyHorse-reference-to-video <span id="hh0374" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Unit prices vary by output video resolution (480P/720P/1080P). Failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-r2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.07/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>10 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.14&#47;s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.18/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.24/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-r2v</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.061885/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-r2v</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-r2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-r2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165026/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>happyhorse-1.1-r2v</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.0618845/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.165026/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyHorse-Video Editing <span id="hh0434" />

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

Billing rule: Both the input video and the output video are billed based on the <strong>seconds of video</strong>.

Failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-video-edit</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>10 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.24/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-video-edit</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-video-edit</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-video-edit</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.220034/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyhorse-1.0-video-edit</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.123769/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.220034/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan3.0-Video Generation <span id="wan30video_intl_h3" />

Billing rule: Both the input video and the output video are billed based on the <strong>seconds of video</strong>.

Failed requests do not incur fees or consume the free quota.

Billing formula: Billable duration = Input video duration + Output video duration.

- The billable duration of the input video is the <strong>actual number of seconds of video input</strong>.
- The billable duration of the output video is the <strong>number of seconds of video successfully generated</strong>.
- The free quota is a total of <strong>30 seconds</strong> for input video duration plus output video duration.

When resources are tight, individual wan3.0-video-prime tasks may be downgraded to wan3.0-video for inference. The system automatically identifies such tasks and bills them at the unit price of wan3.0-video. The model that actually serves the request is determined by the served\_model field in the usage object of the API response.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.28/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>30 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.2/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video-prime</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0636/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.127199/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.254399/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan3.0-video</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>$0.041256/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.082513/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.165025/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan-T2V <span id="86ece99b2f50f" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Unit prices vary by output video resolution (480P/720P/1080P). Failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v-2026-06-12</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v-2026-04-25</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.5-t2v-preview</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-t2v-plus</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.02&#47;s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.1-t2v-turbo</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.036/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>50 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.036/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-t2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.10/s</p></td><td style={{ verticalAlign: "top" }}><p>50 s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v-2026-06-12</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v-2026-04-25</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-t2v</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-t2v</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.5-t2v-preview</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.043006/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-t2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.02007/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wanx2.1-t2v-turbo</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034405/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034405/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-t2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-t2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>United States</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx-I2V <span id="c0aa9e71a7o7e" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution; failed requests do not incur fees or consume the free quota.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-i2v-2026-04-25</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-i2v-2026-04-25</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx-I2V based on first frame <span id="6a7bc3a52avs8" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution and video type (with audio/without audio); failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /><col style={{ width: "16.666667%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>wan2.6-i2v-flash</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.025/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0375/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.5-i2v-preview</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.05&#47;s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-i2v-flash</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.015/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.036/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-i2v-plus</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.02/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.1-t2v-turbo</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.036&#47;s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>50 s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.036&#47;s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-t2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td style={{ verticalAlign: "top" }}><p>50 s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>wan2.6-i2v-flash</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.043006/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.021503/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035838/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.5-i2v-preview</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.043006/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-i2v-plus</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.02007/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wanx2.1-t2v-turbo</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034405/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.034405/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-t2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>Video without audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-i2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>United States</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx-I2V based on first and last frames <span id="6848a5352fzqb" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution; failed requests do not incur fees or consume the free quota.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.2-kf2v-flash</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.015/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.036/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>$0.07/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-kf2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td style={{ verticalAlign: "top" }}><p>50 s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>wan2.2-kf2v-flash</p></td><td style={{ verticalAlign: "top" }}><p>480P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014335/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.068809/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-kf2v-plus</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wanx-reference-to-video <span id="dd0b9a92689i4" />

Billing rule: Both the input video and the output video are billed based on the <strong>seconds of video</strong>.

Failed requests do not incur fees or consume the free quota.

Billing formula: Billing duration = Input video duration (up to 5 seconds) + Output video duration.

- The billable duration of the input video does not exceed <strong>5 seconds</strong>. For the calculation rules, see [Billing and throttling](/help/en/model-studio/video-to-video-guide#6f5774ce5fqie).
- The billable duration of the output video is <strong>the number of seconds of the successfully generated video</strong>.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.67%" }} /><col style={{ width: "16.65%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-r2v-2026-06-12</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>&#36;0.15&#47;s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>wan2.6-r2v-flash</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.05/s</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.075/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.025/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0375/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-r2v-2026-06-12</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>wan2.6-r2v-flash</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.043006/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071676/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.021503/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.035838/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.6-r2v</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Video with audio</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan-Video Editing <span id="d8f6ea7b9coxw" />

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

Billing rule: For wan2.7-videoedit, both the input video and the output video are billed by <strong>video seconds</strong>; for wan2.1-vace-plus (wanx2.1-vace-plus in China (Beijing)), only the output video is billed by <strong>video seconds</strong>.

Failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-videoedit</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.10/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.1-vace-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.10/s</p></td><td style={{ verticalAlign: "top" }}><p>50 s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input and output unit prices</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.7-videoedit</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.086012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353/s</p></td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wanx2.1-vace-plus</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.100347/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan-Digital Human <span id="6c802ca81bz7g" />

- wan2.2-s2v-detect: The input is billed, and the output is not billed. The input is billed by the number of images detected; as long as the request succeeds (regardless of whether the detection passes), each input image is billed once.
- wan2.2-s2v: The input is not billed, and the output is billed by the number of seconds of the successfully generated video. Different output video resolutions (480P/720P) have different unit prices; failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-s2v-detect</p></td><td style={{ verticalAlign: "top" }}><p>Input image: \$0.000574/image</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>wan2.2-s2v</p></td><td style={{ verticalAlign: "top" }}><p>Output video:</p><ul><li><p>480P: \$0.071677/s</p></li><li><p>720P: \$0.129018/s</p></li></ul></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan-Image-to-Action <span id="188c391aadta8" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Different output video modes (standard mode/professional mode) have different unit prices; failed requests do not incur fees or consume the free quota.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-animate-move</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>Standard mode<code>wan-std</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.12/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Professional mode<code>wan-pro</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.18/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-animate-move</p></td><td style={{ verticalAlign: "top" }}><p>Standard mode<code>wan-std</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.06/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Professional mode<code>wan-pro</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.09/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Wan-Video Person Replacement <span id="06ddd139cc6ez" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Different output video modes (standard mode/professional mode) have different unit prices; failed requests do not incur fees or consume the free quota.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-animate-mix</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>Standard mode<code>wan-std</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.18/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Professional mode<code>wan-pro</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.26/s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video mode</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>wan2.2-animate-mix</p></td><td style={{ verticalAlign: "top" }}><p>Standard mode<code>wan-std</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.09/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Professional mode<code>wan-pro</code></p></td><td style={{ verticalAlign: "top" }}><p>\$0.13/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Talking Portrait VideoRetalk <span id="27b3823b8ecny" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Unified pricing applies; failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>videoretalk</p></td><td style={{ verticalAlign: "top" }}><p>\$0.011469/s</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Video Style Repainting <span id="df4eea8a55qpg" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

Different output video resolutions (540P/720P) have different unit prices; failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>video-style-transform</p></td><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028671/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.071677/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Vidu-Reference-to-Video <span id="vidu-r2v-intl-h3" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution; failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={3} style={{ verticalAlign: "top" }}><p>vidu/viduq3-mix\_reference2video</p></td><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.08/s</p></td><td rowSpan={3} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.12/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.145/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>vidu/viduq3-ad\_reference2video</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.125/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.15/s</p></td></tr><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>vidu/viduq3-drama\_reference2video</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Vidu-I2V-First Frame <span id="vidu-i2v-intl-h3" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution; failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>vidu/viduq2-pro-fast\_img2video</p></td><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.016/ s</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Aishi-T2V <span id="pxt002a0h3001" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution and video type (with audio/without audio); failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={8} style={{ verticalAlign: "top" }}><p>pixverse/pixverse-v6-t2v</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td><td rowSpan={8} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.054/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.103/ s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.023/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.08/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Aishi-I2V-Based on First Frame <span id="pxi002a0h3001" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution and video type (with audio/without audio); failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={8} style={{ verticalAlign: "top" }}><p>pixverse/pixverse-v6-it2v</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td><td rowSpan={8} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.054/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.103/ s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.023/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.08/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Aishi-I2V-Based on First and Last Frame <span id="pxk002a0h3001" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution and video type (with audio/without audio); failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={8} style={{ verticalAlign: "top" }}><p>pixverse/pixverse-v6-kf2v</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td><td rowSpan={8} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.054/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.103/ s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.023/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.08/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Aishi-Reference-to-Video <span id="pxr002a0h3001" />

Billing rule: Input is not billed; output is billed based on the <strong>seconds of video</strong> successfully generated.

The unit price varies depending on the output video resolution and video type (with audio/without audio); failed requests do not incur fees or consume the free quota.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video type</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output video resolution</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td rowSpan={8} style={{ verticalAlign: "top" }}><p>pixverse/pixverse-v6-r2v</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video with audio</p><p><code>audio=true</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td><td rowSpan={8} style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.054/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.103/ s</p></td></tr><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Video without audio</p><p><code>audio=false</code></p></td><td style={{ verticalAlign: "top" }}><p>360P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.023/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>540P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.032/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>720P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.04/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>1080P</p></td><td style={{ verticalAlign: "top" }}><p>\$0.08/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## World Model <span id="ho_world_model_h2" />

### HappyOyster-World Exploration (Adventure) <span id="ho_adventure_pricing" />

Billing rule:

- World creation: You are billed based on the number of worlds created, `Fee = Number of world creations × unit price`.
- World experience: You are billed based on the duration of the output video in seconds, `Fee = Video duration × unit price`. Only 480P is supported.
- Failed requests are not charged.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-adventure</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>World creation</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0077/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0308/ s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33%" }} /><col style={{ width: "33%" }} /><col style={{ width: "34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-adventure</p></td><td style={{ verticalAlign: "top" }}><p>World creation</p></td><td style={{ verticalAlign: "top" }}><p>\$0.007067/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028267/ s</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={2} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-adventure</p></td><td rowSpan={2} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>World creation</p></td><td style={{ verticalAlign: "top" }}><p>\$0.007067/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028267/ s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyOyster-Real-time Directing <span id="ho_directing_pricing" />

Billing rule:

- World creation: You are billed based on the number of worlds created, `Fee = Number of world creations × unit price`. Whether reference images are used affects the unit price: requests without reference images and those with reference images are billed at different rates.
- Instruction injection: You are billed based on the number of instructions injected, `Fee = Number of instructions × unit price`.
- World experience: You are billed based on the duration of the output video in seconds, `Fee = Video duration × unit price`. The unit price varies by resolution (480P/720P).
- Failed requests are not charged.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={5} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-directing</p></td><td rowSpan={5} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>World creation (without reference image)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.3113/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World creation (with reference image)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0077/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Instruction injection</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0154/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0539/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World Experience (720P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0858/second</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={5} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-directing</p></td><td rowSpan={5} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>World creation (without reference image)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.282666/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World creation (with reference image)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.007067/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Instruction injection</p></td><td style={{ verticalAlign: "top" }}><p>\$0.014133/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.049466/second</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World Experience (720P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.077733/second</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### HappyOyster-Acting <span id="ho_acting_pricing" />

Billing rule:

- World creation: Billed based on the number of times worlds are created, `Fee = Number of world creations × Unit price`.
- Instruction injection: Billed based on the number of injected instructions, `Fee = Number of instructions × Unit price`.
- World experience: Billed based on the duration of output videos (in seconds), `Fee = Video duration × Unit price`. Unit prices vary across resolutions (480P/720P).
- Failed requests do not incur any fees.

<Note>
  The following models have no free quota in all regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-acting<br />(Invite-only beta)</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>World creation</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0077/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Instruction injection</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0077/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0308/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World Experience (720P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0462/second</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Billing item</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price</strong></p></th></tr></thead><tbody><tr><td rowSpan={4} style={{ verticalAlign: "top" }}><p>happyoyster-1.0-acting<br />(Invite-only beta)</p></td><td rowSpan={4} style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>World creation</p></td><td style={{ verticalAlign: "top" }}><p>\$0.007067/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>Instruction injection</p></td><td style={{ verticalAlign: "top" }}><p>\$0.007067/Times</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World experience (480P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.028267/ s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>World Experience (720P)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.0424/second</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Speech recognition <span id="speech-recognition-pricing" /> <span id="17c7fc783ejgs" /> <span id="speech-recognition-speech-to-text-and-translation-speech-to-text-in-a-specified-language" />

### Qwen-Audio-ASR <span id="25d297a26d5f0" />

Billing rule:

- `qwen-audio-3.1-asr-flash`: Billed separately based on the number of input and output tokens.
- `qwen-audio-3.0-asr-flash`: Billed based on the duration of input audio in seconds; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "35%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Service Deployment Scope</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th><th style={{ verticalAlign: "top" }}><p style={{ marginTop: 0 }}><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>0.15 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.47 USD/million tokens</td><td style={{ verticalAlign: "top" }}>1 million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>\$0.000035/second</td><td style={{ verticalAlign: "top" }}>Not billed</td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash</span></td><td style={{ verticalAlign: "top" }}>0.113 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.382 USD/million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash</span></td><td style={{ verticalAlign: "top" }}>\$0.00003/second</td><td style={{ verticalAlign: "top" }}>Not billed</td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-Audio-ASR-Streaming <span id="96a8149b715y6" />

Billing rule:

- `qwen-audio-3.1-asr-flash-streaming`: Billed separately based on the number of input and output tokens.
- `qwen-audio-3.0-asr-flash-streaming`: Billed based on the duration of input audio in seconds; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "35%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Service Deployment Scope</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th><th style={{ verticalAlign: "top" }}><p style={{ marginTop: 0 }}><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash-streaming</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>0.93 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.70 USD/million tokens</td><td style={{ verticalAlign: "top" }}>1 million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash-streaming</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>\$0.00009/second</td><td style={{ verticalAlign: "top" }}>Not billed</td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash-streaming</span></td><td style={{ verticalAlign: "top" }}>0.848 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.636 USD/million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash-streaming</span></td><td style={{ verticalAlign: "top" }}>\$0.000047/second</td><td style={{ verticalAlign: "top" }}>Not billed</td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-Audio-ASR-Filetrans <span id="a1f6d63ed291m" />

Billing rule:

- `qwen-audio-3.1-asr-flash-filetrans`: Billed separately based on the number of input and output tokens.
- `qwen-audio-3.0-asr-flash-filetrans`: Billed based on the duration of input audio in seconds; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "35%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "15%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Service Deployment Scope</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th><th style={{ verticalAlign: "top" }}><p style={{ marginTop: 0 }}><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash-filetrans</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>0.15 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.47 USD/million tokens</td><td style={{ verticalAlign: "top" }}>1 million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash-filetrans</span></td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>\$0.000035/second</td><td style={{ verticalAlign: "top" }}>Not billed</td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price</strong></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.1-asr-flash-filetrans</span></td><td style={{ verticalAlign: "top" }}>0.113 USD/million tokens</td><td style={{ verticalAlign: "top" }}>0.382 USD/million tokens</td></tr><tr><td style={{ verticalAlign: "top" }}><span>qwen-audio-3.0-asr-flash-filetrans</span></td><td style={{ verticalAlign: "top" }}>\$0.000032/second</td><td style={{ verticalAlign: "top" }}>Not billed</td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-Audio-ASR-Message <span id="asr-message" />

Billing rule: Billing is based on the number of input and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "30%" }} /><col style={{ width: "14%" }} /><col style={{ width: "18%" }} /><col style={{ width: "18%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}>Model ID</th><th style={{ verticalAlign: "top" }}>Service Deployment Scope</th><th style={{ verticalAlign: "top" }}>Input unit price (per million tokens)</th><th style={{ verticalAlign: "top" }}>Output unit price (per million tokens)</th><th style={{ verticalAlign: "top" }}><p>Free quota<a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}>qwen-audio-3.1-asr-flash-message</td><td style={{ verticalAlign: "top" }}>International</td><td style={{ verticalAlign: "top" }}>USD 0.93</td><td style={{ verticalAlign: "top" }}>USD 0.70</td><td style={{ verticalAlign: "top" }}>1 million tokens</td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "44%" }} /><col style={{ width: "28%" }} /><col style={{ width: "28%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}>Model ID</th><th style={{ verticalAlign: "top" }}>Input unit price (per million tokens)</th><th style={{ verticalAlign: "top" }}>Output unit price (per million tokens)</th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}>qwen-audio-3.1-asr-flash-message</td><td style={{ verticalAlign: "top" }}>USD 0.848</td><td style={{ verticalAlign: "top" }}>USD 0.636</td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "36%" }} /><col style={{ width: "18%" }} /><col style={{ width: "23%" }} /><col style={{ width: "23%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}>Model ID</th><th style={{ verticalAlign: "top" }}>Service Deployment Scope</th><th style={{ verticalAlign: "top" }}>Input unit price (per million tokens)</th><th style={{ verticalAlign: "top" }}>Output unit price (per million tokens)</th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}>qwen-audio-3.1-asr-flash-message</td><td style={{ verticalAlign: "top" }}>Japan</td><td style={{ verticalAlign: "top" }}>USD 0.93</td><td style={{ verticalAlign: "top" }}>USD 0.70</td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen ASR <span id="952cd7e396d3l" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash-filetrans
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000035/s
          </td>

          <td style={{ verticalAlign: "top" }}>
            36,000 s (10 hours)
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000035/s
          </td>

          <td style={{ verticalAlign: "top" }}>
            36,000 s (10 hours)
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "50%" }} />

        <col style={{ width: "50%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash-filetrans
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000032/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000032/s
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-asr-flash</p></td><td style={{ verticalAlign: "top" }}><p>United States</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000035/second</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen ASR-Realtime <span id="76cc7d40cdulz" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000090/s
          </td>

          <td style={{ verticalAlign: "top" }}>
            36,000 s (10 hours)
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "50%" }} />

        <col style={{ width: "50%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3-asr-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000047/s
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Fun-ASR <span id="9c4507bf9dwau" />

#### Recording file recognition <span id="4da4da5a123i6" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000035/s
          </td>

          <td style={{ verticalAlign: "top" }}>
            36,000 s (10 hours)
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-flash-2026-06-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000035/s
          </td>

          <td style={{ verticalAlign: "top" }}>
            36,000 s (10 hours)
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "50%" }} />

        <col style={{ width: "50%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000032/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-flash-2026-06-15
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.00003/s
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

#### Real-time Speech Recognition <span id="4a11d826549j8" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>fun-asr-realtime</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.00009/second</p></td><td style={{ verticalAlign: "top" }}><p>36,000 s (10 hours)</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "50%" }} />

        <col style={{ width: "50%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000047/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-realtime-2026-02-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000047/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-mtl-realtime-2025-12-10
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000047/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-flash-8k-realtime

            > The current capability is the same as fun-asr-flash-8k-realtime-2026-01-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000032/s
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            fun-asr-flash-8k-realtime-2026-01-28
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.000032/s
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Paraformer <span id="28625069277d6" />

#### Recording file recognition <span id="0f4e9a2fa4x69" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>paraformer-v2</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000012/s</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>paraformer-8k-v2</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000012/s</p></td></tr></tbody></table>
  </Tab>
</Tabs>

#### Real-time Speech Recognition <span id="c515644d6945l" />

Billing rule: Billing is based on the number of seconds of input audio; output is not billed.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>paraformer-realtime-v2</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000035/second</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>paraformer-realtime-8k-v2</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000035/second</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Speech Synthesis <span id="speech-synthesis-pricing" /> <span id="25932620fbd41" /> <span id="speech-synthesis-text-to-speech" />

<strong>Character counting rules</strong>: For models in this section that are billed based on character count (input unit price is specified as "per 10,000 characters"), the number of characters in the input text is counted based on the following rules:

- A Chinese character (including Simplified Chinese characters, Traditional Chinese characters, Japanese kanji, and Korean hanja) counts as 2 characters.
- Other characters (such as an English letter, a digit, a punctuation mark, a space, a Japanese kana character, or a Korean Hangul letter) count as 1 character.
- When SSML is used, the SSML tags themselves are not counted; only the text to be synthesized is counted.

<strong>Examples</strong>: Two Chinese characters count as 4 characters (2+2); a Chinese character, an English letter, another Chinese character, and three digits count as 8 characters (2+1+2+1+1+1); two Chinese characters and a period count as 5 characters (2+2+1); a Chinese character, a space, another Chinese character, and a period count as 6 characters (2+1+2+1).

### Qwen-Audio-TTS <span id="qattintl002h3" />

Billing rule: qwen-audio-3.1-tts-flash is billed separately based on the number of input and output tokens; other models are billed based on the number of characters in the input text, and output is not billed.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "30%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "30%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price (per million tokens)</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price (per million tokens)</strong></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><Link href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</Link></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}>qwen-audio-3.1-tts-flash</td><td style={{ verticalAlign: "top" }}>0.23 USD</td><td style={{ verticalAlign: "top" }}>1.87 USD</td><td style={{ verticalAlign: "top" }}>1 million tokens</td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per 10,000 characters)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a><sup>Validity: Within 90 days from the date of Model Studio activation/model release/application approval (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.1-tts-plus
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.3
          </td>

          <td style={{ verticalAlign: "top" }}>
            10,000 characters
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.0-tts-plus
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.2
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.0-tts-flash
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.15
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "40%" }} /><col style={{ width: "30%" }} /><col style={{ width: "30%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><strong>Model ID</strong></th><th style={{ verticalAlign: "top" }}><strong>Input unit price (per million tokens)</strong></th><th style={{ verticalAlign: "top" }}><strong>Output unit price (per million tokens)</strong></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}>qwen-audio-3.1-tts-flash</td><td style={{ verticalAlign: "top" }}>0.212 USD</td><td style={{ verticalAlign: "top" }}>1.696 USD</td></tr></tbody></table>

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333334%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per 10,000 characters)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong> [(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.1-tts-plus
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.2
          </td>

          <td style={{ verticalAlign: "top" }} />
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.0-tts-plus
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.19253
          </td>

          <td style={{ verticalAlign: "top" }} />
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-audio-3.0-tts-flash
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.137521
          </td>

          <td style={{ verticalAlign: "top" }} />
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### CosyVoice <span id="9a2ae328aef50" />

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per 10,000 characters)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$<span>0.26</span></p></td><td style={{ verticalAlign: "top" }}><p>10,000 characters</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3-flash</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$<span>0.13</span></p></td><td style={{ verticalAlign: "top" }}><p>10,000 characters</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per 10,000 characters)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3.5-plus</p></td><td style={{ verticalAlign: "top" }}><p>\$0.22</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3.5-flash</p></td><td style={{ verticalAlign: "top" }}><p>\$0.116</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3-plus</p></td><td style={{ verticalAlign: "top" }}><p>\$0.286706</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v3-flash</p></td><td style={{ verticalAlign: "top" }}><p>\$0.14335</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>cosyvoice-v2</p></td><td style={{ verticalAlign: "top" }}><p>\$0.286706</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-TTS <span id="506c93479ba66" />

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <Tabs>
      <Tab title="Qwen3-TTS-Flash">
        Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

        <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
          <colgroup>
            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />
          </colgroup>

          <thead>
            <tr>
              <th style={{ verticalAlign: "top" }}>
                <strong>Model ID</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Service Deployment Scope</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Input unit price (per 10,000 characters)</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

                <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
              </th>
            </tr>
          </thead>

          <tbody>
            <tr>
              <td style={{ verticalAlign: "top" }}>
                qwen3-tts-flash
              </td>

              <td style={{ verticalAlign: "top" }}>
                International
              </td>

              <td style={{ verticalAlign: "top" }}>
                \$0.1
              </td>

              <td style={{ verticalAlign: "top" }}>
                10,000 characters
              </td>
            </tr>
          </tbody>
        </table>
      </Tab>
    </Tabs>
  </Tab>

  <Tab title="China (Beijing)">
    <Tabs>
      <Tab title="Qwen3-TTS-Flash">
        Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

        <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
          <colgroup>
            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />
          </colgroup>

          <thead>
            <tr>
              <th style={{ verticalAlign: "top" }}>
                <strong>Model ID</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Service Deployment Scope</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Input unit price (per 10,000 characters)</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Output unit price (per 10,000 characters)</strong>
              </th>
            </tr>
          </thead>

          <tbody>
            <tr>
              <td style={{ verticalAlign: "top" }}>
                qwen3-tts-flash
              </td>

              <td style={{ verticalAlign: "top" }}>
                the Chinese mainland
              </td>

              <td style={{ verticalAlign: "top" }}>
                \$0.114682
              </td>

              <td style={{ verticalAlign: "top" }}>
                Not billed
              </td>
            </tr>
          </tbody>
        </table>
      </Tab>

      <Tab title="Qwen-TTS">
        Billing rule: Billed by input tokens and output tokens.

        <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-tts-flash</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>\$0.23</p></td><td style={{ verticalAlign: "top" }}><p>\$1.434</p></td></tr></tbody></table>
      </Tab>
    </Tabs>
  </Tab>
</Tabs>

### Qwen-TTS-Realtime <span id="3aefc5a253jri" />

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <Tabs>
      <Tab title="Qwen3-TTS-Flash-Realtime">
        Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

        <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
          <colgroup>
            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />

            <col style={{ width: "25%" }} />
          </colgroup>

          <thead>
            <tr>
              <th style={{ verticalAlign: "top" }}>
                <strong>Model ID</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Service Deployment Scope</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Input unit price (per 10,000 characters)</strong>
              </th>

              <th style={{ verticalAlign: "top" }}>
                <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

                <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
              </th>
            </tr>
          </thead>

          <tbody>
            <tr>
              <td style={{ verticalAlign: "top" }}>
                qwen3-tts-flash-realtime
              </td>

              <td style={{ verticalAlign: "top" }}>
                International
              </td>

              <td style={{ verticalAlign: "top" }}>
                \$0.13
              </td>

              <td style={{ verticalAlign: "top" }}>
                Alibaba Cloud Model Studio activated after 00:00 on November 13, 2025: 10,000 characters
              </td>
            </tr>
          </tbody>
        </table>
      </Tab>
    </Tabs>
  </Tab>

  <Tab title="China (Beijing)">
    <Tabs>
      <Tab title="Qwen3-TTS-Flash-Realtime">
        Billing rule: Fees are charged based on the number of characters in the input text. Output is not billed.

        <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per 10,000 characters)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-tts-flash-realtime</p></td><td style={{ verticalAlign: "top" }}><p>the Chinese mainland</p></td><td style={{ verticalAlign: "top" }}><p>\$0.143353</p></td><td style={{ verticalAlign: "top" }}><p>Not billed</p></td></tr></tbody></table>
      </Tab>
    </Tabs>
  </Tab>
</Tabs>

## Audio Understanding <span id="audio-understanding-pricing" />

### Qwen-Audio-Understanding <span id="qwen-audio-understanding-pricing" />

Input and output tokens are billed separately.

<Tabs>
  <Tab title="Singapore">
    <table style={{ tableLayout: "fixed" }}>
      <colgroup>
        <col style={{ width: "40%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th>Model ID</th>
          <th>Input (USD per million tokens)</th>
          <th>Output (USD per million tokens)</th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td>
            qwen-audio-3.1-understanding
          </td>

          <td>
            0.9
          </td>

          <td>
            0.41
          </td>

          <td>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ tableLayout: "fixed" }}>
      <colgroup>
        <col style={{ width: "40%" }} />

        <col style={{ width: "30%" }} />

        <col style={{ width: "30%" }} />
      </colgroup>

      <thead>
        <tr>
          <th>Model ID</th>
          <th>Input (USD per million tokens)</th>
          <th>Output (USD per million tokens)</th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td>
            qwen-audio-3.1-understanding
          </td>

          <td>
            0.848
          </td>

          <td>
            0.382
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

## Audio Generation <span id="audio-generation-pricing" />

### Qwen-Audio-TTS-Next <span id="qwen-audio-tts-next-pricing" />

Input and output tokens are billed separately.

<Tabs>
  <Tab title="Singapore">
| Model ID                | Input unit price (USD/million tokens) | Output unit price (USD/million tokens) | Free quota[(Note)](/help/en/model-studio/new-free-quota#977b13081ab56)<br /><sup>Validity: Within 90 days from the date of Model Studio activation/model release/application approval (whichever is later)</sup> |
| ----------------------- | ------------------------------------- | -------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| qwen-audio-3.1-tts-next | 0.93                                  | 1.87                                   | 1 million tokens                                                                                                                                                                                            |
  </Tab>

  <Tab title="China (Beijing)">
| Model ID                | Input unit price (USD/million tokens) | Output unit price (USD/million tokens) |
| ----------------------- | ------------------------------------- | -------------------------------------- |
| qwen-audio-3.1-tts-next | 0.848                                 | 1.696                                  |
  </Tab>
</Tabs>

## Voice Chat <span id="voice-chat-pricing" /> <span id="58955b435ecye" />

### Qwen-Audio-Realtime <span id="46dc442d219n9" /> <span id="realtime-voice-chat" />

The realtime voice chat model supports text and audio input and output, and bills input tokens and output tokens separately. Audio tokens are converted based on duration: `Total number of tokens = Audio duration (in seconds) * 12.5`. Durations of less than 1 second are counted as 1 second.

When only text is output, fees are charged at the text output unit price; when both text and audio are output, output fees are charged only for the audio, and the accompanying text is not charged additional output fees.

In multi-turn conversations, consistent with text LLMs, the model maintains the complete conversation context to ensure coherent conversations. Historical conversation content is processed and billed as input in subsequent turns, so the number of input tokens in each turn gradually increases as the conversation progresses. The specific billing methods for each type of content are as follows:

- <strong>Audio and text input by the user</strong>: counted as context and billed as input in each subsequent turn of the conversation. Audio is billed by audio tokens, and text is billed by text tokens.
- <strong>instructions set by the user</strong>: billed once per turn by text tokens.
- <strong>Text output by the model</strong>: counted as context by text tokens and billed as input in each subsequent turn of the conversation.
- <strong>Audio output by the model</strong>: billed by audio tokens only once at output, and not counted as context.

> As the number of conversation turns increases, the number of tokens accumulated in the context grows progressively. We recommend that you control the number of conversation turns per session appropriately, or start a new session at an appropriate time to optimize usage costs.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Audio</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.1-realtime-plus</span></p></td><td style={{ verticalAlign: "top" }}><p><span>International</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.8</p></td><td style={{ verticalAlign: "top" }}><p>\$6.4</p></td><td style={{ verticalAlign: "top" }}><p>\$6.4</p></td><td style={{ verticalAlign: "top" }}><p>\$24</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.1-realtime-flash</span></p></td><td style={{ verticalAlign: "top" }}><p><span>International</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.23</p></td><td style={{ verticalAlign: "top" }}><p>\$0.93</p></td><td style={{ verticalAlign: "top" }}><p>\$0.7</p></td><td style={{ verticalAlign: "top" }}><p>\$1.87</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.0-realtime-plus</span></p></td><td style={{ verticalAlign: "top" }}><p><span>International</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.8</p></td><td style={{ verticalAlign: "top" }}><p>\$6.4</p></td><td style={{ verticalAlign: "top" }}><p>\$6.4</p></td><td style={{ verticalAlign: "top" }}><p>\$24</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.0-realtime-flash</span></p></td><td style={{ verticalAlign: "top" }}><p><span>International</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.23</p></td><td style={{ verticalAlign: "top" }}><p>\$0.93</p></td><td style={{ verticalAlign: "top" }}><p>\$0.7</p></td><td style={{ verticalAlign: "top" }}><p>\$1.87</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Audio</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.1-realtime-plus</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.707</p></td><td style={{ verticalAlign: "top" }}><p>\$5.653</p></td><td style={{ verticalAlign: "top" }}><p>\$5.653</p></td><td style={{ verticalAlign: "top" }}><p>\$21.2</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.1-realtime-flash</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.212</p></td><td style={{ verticalAlign: "top" }}><p>\$0.848</p></td><td style={{ verticalAlign: "top" }}><p>\$0.636</p></td><td style={{ verticalAlign: "top" }}><p>\$1.696</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.0-realtime-plus</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.688</p></td><td style={{ verticalAlign: "top" }}><p>\$5.501</p></td><td style={{ verticalAlign: "top" }}><p>\$5.501</p></td><td style={{ verticalAlign: "top" }}><p>\$20.628</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p><span>qwen-audio-3.0-realtime-flash</span></p></td><td style={{ verticalAlign: "top" }}><p>\$0.212</p></td><td style={{ verticalAlign: "top" }}><p>\$0.848</p></td><td style={{ verticalAlign: "top" }}><p>\$0.636</p></td><td style={{ verticalAlign: "top" }}><p>\$1.696</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Qwen-Audio-Live <span id="qwen-audio-live-pricing" />

Qwen-Audio-Live is billed based on the session duration (in seconds). After a successful connection, each session is billed for at least 3 seconds. Sending text messages, muting, or being idle during a session is still billed based on the session duration. When Model Studio calls the backend model, it is billed separately based on the actual token usage and unit price of that model.

<Tabs>
  <Tab title="Singapore">
| Model ID              | Unit price (USD/second) |
| --------------------- | ----------------------- |
| `qwen-audio-3.1-live` | 0.000710                |

    The free quota is 36,000 seconds (10 hours) and applies only to the Singapore region. It is valid for 90 days, calculated from the later of the date when you activate Alibaba Cloud Model Studio, the model release date, or the date when your model application is approved. You can view the quota and balance in the console. For more information, see [Free quota for new users](/help/en/model-studio/new-free-quota#977b13081ab56).
  </Tab>

  <Tab title="China (Beijing)">
| Model ID              | Unit price (USD/second) |
| --------------------- | ----------------------- |
| `qwen-audio-3.1-live` | 0.000471                |
  </Tab>
</Tabs>

## Audio and Video Translation <span id="audio-video-translation-pricing" />

### Qwen-LiveTranslate-Flash-Realtime <span id="60c768c0e0ipk" />

Billing rule: billed by input tokens and output tokens. For the token calculation rules for different modalities, see [Billing Details](/help/en/model-studio/qwen3-5-livetranslate-flash-realtime#6a95f2fc38za0).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />

        <col style={{ width: "14.285714%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Input: Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input: Image</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output: Text</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output: Audio</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-livetranslate-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.55
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$20
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$30
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-livetranslate-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.55
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$20
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$30
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-livetranslate-flash-realtime-2026-05-19
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$7.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.55
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$20
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$30
          </td>

          <td style={{ verticalAlign: "top" }}>
            <p>None</p>
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th rowSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th colSpan={2} style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>

        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Input: Audio</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input: Image</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output: Text</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output: Audio</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.8-livetranslate-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$5.653
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.466
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$14.133
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$22.613
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-livetranslate-flash-realtime
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$5.501
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.454
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$13.752
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$22.003
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen3.5-livetranslate-flash-realtime-2026-05-19
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$5.501
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.454
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$13.752
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$22.003
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Qwen-LiveTranslate-Flash <span id="17b730348eru6" />

Billing rule: billed by input tokens and output tokens. For the token calculation rules for different modalities, see [Billing Details](/help/en/model-studio/qwen3-livetranslate-flash#e02a82e668y2c).

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /><col style={{ width: "14.285714%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Input: Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Image</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Audio</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-livetranslate-flash</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$1.577</p></td><td style={{ verticalAlign: "top" }}><p>\$0.631</p></td><td style={{ verticalAlign: "top" }}><p>\$1.577</p></td><td style={{ verticalAlign: "top" }}><p>\$6.308</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3-livetranslate-flash-2025-12-01</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$1.577</p></td><td style={{ verticalAlign: "top" }}><p>\$0.631</p></td><td style={{ verticalAlign: "top" }}><p>\$1.577</p></td><td style={{ verticalAlign: "top" }}><p>\$6.308</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /><col style={{ width: "20%" }} /></colgroup><thead><tr><th rowSpan={2} style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th colSpan={2} style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th></tr><tr><th style={{ verticalAlign: "top" }}><p><strong>Input: Audio</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input: Image</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Text</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output: Audio</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-livetranslate-flash</p></td><td style={{ verticalAlign: "top" }}><p>\$1.434</p></td><td style={{ verticalAlign: "top" }}><p>\$0.573</p></td><td style={{ verticalAlign: "top" }}><p>\$1.434</p></td><td style={{ verticalAlign: "top" }}><p>\$5.734</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3-livetranslate-flash-2025-12-01</p></td><td style={{ verticalAlign: "top" }}><p>\$1.434</p></td><td style={{ verticalAlign: "top" }}><p>\$0.573</p></td><td style={{ verticalAlign: "top" }}><p>\$1.434</p></td><td style={{ verticalAlign: "top" }}><p>\$5.734</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Voice Cloning/Design <span id="voice-cloning-design-pricing" />

### Qwen-TTS Voice Cloning <span id="d8d387976787q" />

Billing rule: billed by the number of newly created voices.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price (per voice)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-voice-enrollment</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.01</p></td><td style={{ verticalAlign: "top" }}><p>1000 voices/account</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Unit price (per voice)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen-voice-enrollment</p></td><td style={{ verticalAlign: "top" }}><p>\$0.01</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Music Generation <span id="music-generation-pricing" /> <span id="441c5a3c5fl0b" />

### Fun-Music <span id="fun-music-pricing" />

<Note>
  This model is about to be deprecated. For more information, see the [deprecation notice](https://www.alibabacloud.com/en/notice/detail?_p_lc=1\&id=2345).
</Note>

Billing rule: billed by the number of seconds of output audio; input is not billed.

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per second)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>fun-music-preview</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000695</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>fun-music-v1</p></td><td style={{ verticalAlign: "top" }}><p>\$0.000275</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Text Embedding <span id="28e648e93b9e2" />

Billing rule: billed by input tokens; output is not billed.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3.7-text-embedding</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.07</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3.7-text-embedding</p></td><td style={{ verticalAlign: "top" }}><p>Global</p></td><td style={{ verticalAlign: "top" }}><p>\$0.069</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>text-embedding-v4</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.07</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>text-embedding-v3</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.07</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>text-embedding-v4</p></td><td style={{ verticalAlign: "top" }}><p>\$0.072</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.49%" }} /><col style={{ width: "33.49%" }} /><col style={{ width: "33.02%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>text-embedding-v4</p></td><td style={{ verticalAlign: "top" }}><p>Hong Kong (China)</p></td><td style={{ verticalAlign: "top" }}><p>\$0.07</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Multimodal Embedding <span id="c097a6f0fe01y" />

Billing rule: billed by input tokens; output is not billed.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per 1 million input tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>tongyi-embedding-vision-plus</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.09</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>tongyi-embedding-vision-flash</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>Image/Video: \$0.03</p><p>Text: \$0.09</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /><col style={{ width: "33.333333%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-vl-embedding</p></td><td style={{ verticalAlign: "top" }}><p>Image/Video: \$0.258</p><p>Text: \$0.1</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>multimodal-embedding-v1</p></td><td style={{ verticalAlign: "top" }}><p>Free trial</p></td><td style={{ verticalAlign: "top" }}><p>No token quota limit</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Reranking Model <span id="62cc3021600k0" />

Billing rule: billed by input tokens; output is not billed.

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Service Deployment Scope</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p><p><sup>Validity: Within 90 days from the date of Bailian activation/model release/application approval (whichever is later)</sup></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-rerank</p></td><td style={{ verticalAlign: "top" }}><p>International</p></td><td style={{ verticalAlign: "top" }}><p>\$0.1</p></td><td style={{ verticalAlign: "top" }}><p>1 million tokens</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "50%" }} /><col style={{ width: "50%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>qwen3-rerank</p></td><td style={{ verticalAlign: "top" }}><p>Text Input: \$0.069</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>qwen3-vl-rerank</p></td><td style={{ verticalAlign: "top" }}><p>Text Input: \$0.1</p><p>Image Input: \$0.258</p></td></tr><tr><td style={{ verticalAlign: "top" }}><p>gte-rerank-v2</p></td><td style={{ verticalAlign: "top" }}><p>Text Input: \$0.115</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Industry Models <span id="25e65689b1jsa" />

### Intention Recognition <span id="80644c3df3189" />

<Tabs>
  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /><col style={{ width: "25%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Output unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong><a href="/help/en/model-studio/new-free-quota#591f3dfedfyzj">(Note)</a></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>tongyi-intent-detect-v3</p></td><td style={{ verticalAlign: "top" }}><p>\$0.058</p></td><td style={{ verticalAlign: "top" }}><p>\$0.144</p></td><td style={{ verticalAlign: "top" }}><p>None</p></td></tr></tbody></table>
  </Tab>
</Tabs>

### Role Assumption <span id="f4e51c1e39wf3" />

Billing rule: Billed by input tokens and output tokens.

<Note>
  The following models have a free quota only in the Singapore region; no free quota is available in other regions.
</Note>

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />

        <col style={{ width: "20%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Free quota</strong>[(Note)](/help/en/model-studio/new-free-quota#591f3dfedfyzj)

            <sup>Validity: within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later)</sup>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-flash-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.05
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character-ja
          </td>

          <td style={{ verticalAlign: "top" }}>
            International
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.5
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$1.4
          </td>

          <td style={{ verticalAlign: "top" }}>
            1 million tokens
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333333%" }} />

        <col style={{ width: "33.333333%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-flash-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.034
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.203
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>

        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-flash-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.034
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.203
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}>
      <colgroup>
        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />

        <col style={{ width: "25%" }} />
      </colgroup>

      <thead>
        <tr>
          <th style={{ verticalAlign: "top" }}>
            <strong>Model ID</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Service Deployment Scope</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Input unit price (per million tokens)</strong>
          </th>

          <th style={{ verticalAlign: "top" }}>
            <strong>Output unit price (per million tokens)</strong>
          </th>
        </tr>
      </thead>

      <tbody>
        <tr>
          <td style={{ verticalAlign: "top" }}>
            qwen-plus-character

            > [Session Cache](/help/en/model-studio/role-play#6034f997cde74) is offered at a discount
          </td>

          <td style={{ verticalAlign: "top" }}>
            Global
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.115
          </td>

          <td style={{ verticalAlign: "top" }}>
            \$0.287
          </td>
        </tr>
      </tbody>
    </table>
  </Tab>
</Tabs>

### Decision Models <span id="dm-pricing" />

Billing rule: You are billed based on input tokens.

Free quota validity: Within 90 days from the date you activate Model Studio, the model is released, or your application is approved (whichever is later).

<Tabs>
  <Tab title="Singapore">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>decision-model-preview (<a href="/help/en/model-studio/product-announcements">discontinued on December 14, 2026</a>)</p></td><td colSpan={2} style={{ verticalAlign: "top" }}><p>Limited Time Free</p></td></tr><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>1 million tokens</p></td></tr></tbody></table>
  </Tab>

  <Tab title="China (Beijing)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td style={{ verticalAlign: "top" }}><p>decision-model-preview (<a href="/help/en/model-studio/product-announcements">discontinued on December 14, 2026</a>)</p></td><td colSpan={2} style={{ verticalAlign: "top" }}><p>Limited Time Free</p></td></tr><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>No free quota</p></td></tr></tbody></table>
  </Tab>

  <Tab title="United States (Virginia)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>No free quota</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Germany (Frankfurt)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>No free quota</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Japan (Tokyo)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>No free quota</p></td></tr></tbody></table>
  </Tab>

  <Tab title="Hong Kong (China)">
    <table style={{ display: "table", tableLayout: "fixed", width: "100%", overflowWrap: "anywhere" }}><colgroup><col style={{ width: "33.33%" }} /><col style={{ width: "33.33%" }} /><col style={{ width: "33.34%" }} /></colgroup><thead><tr><th style={{ verticalAlign: "top" }}><p><strong>Model ID</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Input unit price (per million tokens)</strong></p></th><th style={{ verticalAlign: "top" }}><p><strong>Free quota</strong></p></th></tr></thead><tbody><tr><td><p>decision-model</p></td><td><p>\$0.042</p></td><td><p>No free quota</p></td></tr></tbody></table>
  </Tab>
</Tabs>

## Token consumption and cost control <span id="h2-token-cost" />

<strong>Billing method for reading files through URLs</strong>: When a file is read through a URL, the file transfer process itself does not consume tokens; after the file content is parsed, it is converted into input tokens for billing, and the consumption depends on the length of the parsed text rather than the file size. If you need to process large files, we recommend using knowledge base chunk indexing to reduce token consumption.

<strong>How to troubleshoot abnormally high Credits consumption in a single request</strong>: Common causes include excessively large input token volumes and enabling Agent mode (which incurs substantial overhead from system prompts, tool definitions, and thinking content). You can optimize costs by compressing historical messages, starting a new conversation, disabling thinking mode, or switching to a lightweight model (such as the Flash series).

<strong>Recommended models for low-frequency call scenarios</strong>: For low-frequency call scenarios such as heartbeat detection, we recommend using low-cost models such as the Qwen Flash series to reduce overall call costs.

<strong>Note on discontinued models</strong>: Discontinued models such as the Qwen2.5 series are no longer available, and their prices cannot be queried. Use the new model versions instead.

## Error codes <span id="mp-errcode-h2" />

If a model call fails and returns an error message, see [Error codes](/help/en/model-studio/error-code) to resolve the issue.