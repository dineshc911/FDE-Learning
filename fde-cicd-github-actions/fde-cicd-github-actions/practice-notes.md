# Practice notes

## What to verify
- [ ] Run the four Python tests locally.
- [ ] Build and start the Docker image.
- [ ] Push the project and root workflow to GitHub.
- [ ] Check a successful Actions run.
- [ ] Prove that a deliberately failing test skips the build on a temporary branch.
- [ ] Restore the test and confirm the next run passes.
- [ ] Configure and validate AWS deployment if authorized.

## Questions to answer in your own words

1. What event triggers the workflow?
2. Why does the build job use `needs: test`?
3. Why are tests run before building a Docker image?
4. Why is the commit SHA used as the image tag?
5. How are GitHub variables different from secrets?
6. Why use OIDC instead of storing AWS access keys?
7. What happens to the deploy job if the build fails?
8. Why is the AWS deployment gated to main and a configuration flag?

## My actual results

- Date:
- Time spent:
- Local pytest result:
- Docker build result:
- Successful Actions run URL:
- Failed Actions run URL:
- AWS deployment status:
- What I changed or learned:
- Blockers:
