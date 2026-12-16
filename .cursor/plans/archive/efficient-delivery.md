# 4.0.17 delivery performance

User request for four performance changes in hadhwaryu/heman-skills on main
dc8d4295fa2fddbe35a91e1acd722a9f4dff5c73. Session 075831ff50a24ee0a52cb39a308f77ac, manual PR only.
Human review and merge before activation. Benchmark a separate README hotfix
after activation against #95. Keep all security checks and full CI.

- Add failing tests for bounded macOS assertions, timing, parallel checks,
  failures and conservative selection in tests/test_efficient_delivery.py.
- Implement verification in tools/verify_delivery.py using the stable test
  environment. Update the workflow and operations guide, version and pins.
  Keep full tests by default. Only allow narrower checks with explicit approval.
- Verify the full suite, security scans and independent review of this head.
  Publish, monitor CI and verify the merged result before the benchmark.
