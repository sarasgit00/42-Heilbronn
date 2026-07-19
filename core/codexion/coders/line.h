/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   line.h                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: sabo-gla <sabo-gla@student.42.fr>          #+#  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026-07-01 00:27:33 by sabo-gla          #+#    #+#             */
/*   Updated: 2026-07-01 00:27:33 by sabo-gla         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef LINE_H
# define LINE_H

# define SCHEDULER_FIFO 0
# define SCHEDULER_EDF 1

typedef struct s_ticket
{
	int			dev_id;
	long long	req_time;
	long long	expiry;
}	t_ticket;

typedef struct s_line
{
	t_ticket	tickets[200];
	int			size;
}	t_line;

void		line_add(t_line *l, t_ticket t, int sched_mode);
t_ticket	line_remove(t_line *l);
int			line_first(t_line *l, t_ticket *out);
void		line_cancel(t_line *l, int dev_id);

#endif