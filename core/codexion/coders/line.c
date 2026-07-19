/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   line.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:27:26 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:27:26 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "line.h"

static void	add_edf(t_line *l, t_ticket t)
{
	int	i;

	i = l->size - 1;
	while (i >= 0)
	{
		if (l->tickets[i].expiry > t.expiry
			|| (l->tickets[i].expiry == t.expiry
				&& l->tickets[i].req_time > t.req_time))
		{
			l->tickets[i + 1] = l->tickets[i];
			i--;
		}
		else
			break ;
	}
	l->tickets[i + 1] = t;
	l->size++;
}

void	line_add(t_line *l, t_ticket t, int sched_mode)
{
	if (l->size >= 200)
		return ;
	if (sched_mode == SCHEDULER_FIFO)
	{
		l->tickets[l->size] = t;
		l->size++;
	}
	else
	{
		add_edf(l, t);
	}
}

t_ticket	line_remove(t_line *l)
{
	t_ticket	root;
	int			i;

	root = l->tickets[0];
	i = 1;
	while (i < l->size)
	{
		l->tickets[i - 1] = l->tickets[i];
		i++;
	}
	l->size--;
	return (root);
}

int	line_first(t_line *l, t_ticket *out)
{
	if (l->size == 0)
		return (0);
	*out = l->tickets[0];
	return (1);
}

void	line_cancel(t_line *l, int dev_id)
{
	int	idx;
	int	i;

	idx = -1;
	i = 0;
	while (i < l->size)
	{
		if (l->tickets[i].dev_id == dev_id)
		{
			idx = i;
			break ;
		}
		i++;
	}
	if (idx == -1)
		return ;
	i = idx + 1;
	while (i < l->size)
	{
		l->tickets[i - 1] = l->tickets[i];
		i++;
	}
	l->size--;
}
