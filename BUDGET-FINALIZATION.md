# Submitting the monthly budget

Before each payout, someone has to send the final list of passing proposals to the network. **If nobody does, no proposal gets paid that month.**

This is one of the duties in [Fuzzbawls' proposal](https://forum.pivx.org/threads/core-devops-fuzz-q4-2026.3036/), and anybody else can do it too. **For the next payout, a second person is needed** who checks at 12:00 UTC on 5 January, and does it if it's still missing.

Any ordinary PIVX wallet can do it. It doesn't need a masternode. It costs 5 PIV each month, plus a small network fee.

## The next one

| | Block | About |
|---|---|---|
| Can be submitted from | 5,742,720 | 5 January 2027, 04:35 UTC |
| Too late to start after | 5,745,500 | 7 January 2027, 04:05 UTC |
| Payout | 5,745,600 | 7 January 2027, 05:50 UTC |

**Go by the block number,** which you can see on [the explorer](https://explorer.pivx.org). The times can move by an hour or two, because a block takes about 61.5 seconds, not exactly a minute.

After that it is every 43,200 blocks, a bit under 31 days. If nobody has done it about four hours after it opens, [a warning](../../labels/automatic) opens here on GitHub by itself.

## Has it been done?

Anyone can check. **Before you pay, check both places,** because a wallet that is missing some votes can hide a list that's already there:

- Open <https://explorer.pivx.org/api/v2/finalizedbudgets>. `{}` means nobody has submitted it yet.
- In a synced PIVX wallet, open the debug console and type `mnfinalbudget show`.

**It's done when you see a budget starting at block 5,745,600 with more than 167 votes.** A good list gets there within about an hour.

**These are not the votes you cast on proposals.** Masternodes check the submitted list by themselves, and vote for it if it matches the proposals they see passing. Owners don't have to do anything. It needs more than 5% of masternodes. With 3,340 of them, that's 168 or more.

It shows which transaction paid the fee, but not who sent it. So whoever does it should post that transaction on the forum.

For a guide to timing: the fee for December's payout was paid 29 blocks after submissions opened, about half an hour ([transaction](https://explorer.pivx.org/tx/f635efff6039d2fda65f4182c8e4b1344f71134affcc3c5ab880049db6363172)).

## How to do it

1. **Use PIVX Core 5.6.1,** only from [the official downloads](https://github.com/PIVX-Project/PIVX/releases/tag/v5.6.1), on a computer that can stay on from 4 January until the payout. If the wallet is new, start by 2 January, because it can take a day to sync.
2. **Use a separate wallet,** not your main one. The easy way is a computer that never had your PIVX wallet on it, or a new user account on your computer. **Never move, rename or delete `wallet.dat` to get an empty wallet,** because that file holds your coins. If you can't make a separate wallet, please leave this to somebody else. Send about 20 PIV to a normal address in the new wallet, not a shielded one.
3. **Set a password.** Click the padlock at the top of the wallet, which says *Wallet Unencrypted*, and write the password down. Without one the wallet can't be locked, and it pays by itself as soon as submissions open.
4. **Add these lines** to `pivx.conf`, then restart the wallet:
   ```
   budgetvotemode=suggest
   staking=0
   ```
   Staking is off because coins that have just staked can't be spent for about 100 minutes, which could delay the fee.
5. **Let it sync fully, and check that the padlock says *Wallet Locked*.** Unlocked for staking isn't good enough, because then it can still pay.
6. **On the morning of 5 January, check both places above.** If somebody has already done it, you're finished.
7. **If not, check your list.** Type `getbudgetprojection` in the debug console. It shows the proposals your wallet will send. If someone else's wallet shows different proposals, don't unlock yet.
8. **Unlock the wallet.** Click the padlock and choose *Unlock Wallet*, not *Staking Only*. At the next block it pays the 5 PIV.
9. **As soon as you see that payment, lock it again.** Click the padlock and choose *Lock Wallet*. If it stays unlocked, it can spend more of your PIV on fees. Leave PIVX Core open. After 6 confirmations it sends the budget by itself, also when it's locked.
10. **After about 10 minutes, check that it's there,** and post the transaction on the forum. If it isn't there after half an hour, look if the payment has at least 6 confirmations, and check both places above again, in case somebody else has done it. If it's still missing, the list of passing proposals has probably changed in between. New votes can also change just its order. Then do steps 8 and 9 once more, which costs another 5 PIV. If that doesn't help, keep the wallet locked and ask on the forum.

**If you're the second person,** check at 12:00 UTC, and unlock only if it still hasn't been done.

Remove those lines from `pivx.conf` when you stop doing this job, or an unlocked wallet will keep paying each month.

*Checked in the PIVX Core 5.6.1 code: `src/budget/budgetmanager.cpp`, `src/crypter.cpp`, `src/qt/pivx/topbar.cpp` and `src/tiertwo/init.cpp`. It hasn't been tried on the live network by the people who wrote this.*
